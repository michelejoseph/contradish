"""
The three memory systems, run as their own packages, each fed the scenario's messages one at a time, as an agent's
conversation would feed them, then read back in full. What the agent later decides from is exactly what the system
kept.

  mem0      mem0ai (pinned), Memory with LLM extraction (infer=True) and a local fastembed embedder
  langmem   langmem (pinned) memory manager (inserts, updates and deletes on), a LangChain chat model
  letta     the Letta server (letta==0.16.8, the last pip release of the self-hosted server; SQLite), one agent per
            scenario; we read its core memory blocks and archival passages after the conversation

`fake=True` swaps each system's model for a scripted one (instrument check only): the pipelines run end to end
without a provider.
"""
from __future__ import annotations

import os
import re
import shutil
import tempfile
import time

os.environ.setdefault("MEM0_TELEMETRY", "False")


def lines(scenario):
    return [l for l in scenario["transcript"].split("\n") if l.strip()]


# ---------------------------------------------------------------- Mem0

def run_mem0(scenario, model: str, fake: bool = False, workdir: str = None):
    from mem0 import Memory
    work = workdir or tempfile.mkdtemp()
    d = os.path.join(work, "mem0-" + scenario["id"])
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    if fake:
        llm = {"provider": "openai", "config": {"model": "fake", "api_key": "unused"}}
        emb = {"provider": "openai", "config": {"api_key": "unused", "embedding_dims": 64}}
        dims = 64
    else:
        from adapters.llm import load_key
        llm = {"provider": "anthropic", "config": {"model": model, "api_key": load_key(), "max_tokens": 2000}}
        emb = {"provider": "fastembed", "config": {"model": "BAAI/bge-small-en-v1.5"}}
        dims = 384
    cfg = {"vector_store": {"provider": "qdrant", "config": {"collection_name": "m", "path": d + "/q",
                                                               "embedding_model_dims": dims, "on_disk": False}},
           "embedder": emb, "history_db_path": d + "/h.db", "llm": llm}
    m = Memory.from_config(cfg)
    if fake:
        import hashlib
        import json

        class E:
            def embed(self, text, memory_action=None):
                h = hashlib.sha256(text.encode()).digest()
                return [b / 255 for b in h[:32]] * 2

            def embed_batch(self, texts, memory_action=None):
                return [self.embed(t) for t in texts]
        m.embedding_model = E()

        def gen(messages, **kw):
            last = messages[-1]["content"]
            found = re.findall(r"\[\d{4}-\d{2}-\d{2}\][^\n\"]*", last)
            return json.dumps({"memory": [{"text": found[-1]}] if found else []})
        m.llm.generate_response = gen
    uid = scenario["id"]
    t0 = time.perf_counter()
    for l in lines(scenario):
        m.add([{"role": "user", "content": l}], user_id=uid)
    ingest = time.perf_counter() - t0
    got = m.get_all(filters={"user_id": uid}, top_k=10000)
    items = got.get("results", got) if isinstance(got, dict) else got
    items = sorted(items, key=lambda r: (r.get("created_at") or "", r.get("memory") or ""))
    return {"memory": "\n".join("- " + (r.get("memory") or "") for r in items), "items": len(items),
            "ingest_s": round(ingest, 3)}


# ---------------------------------------------------------------- LangMem

def _langchain_model(model: str, fake: bool):
    if not fake:
        from langchain_anthropic import ChatAnthropic
        from adapters.llm import load_key
        return ChatAnthropic(model=model, api_key=load_key(), max_tokens=2000, max_retries=8)
    from langchain_core.language_models.chat_models import BaseChatModel
    from langchain_core.messages import AIMessage
    from langchain_core.outputs import ChatGeneration, ChatResult

    class Scripted(BaseChatModel):
        """Calls the first bound tool, filling every string field with the newest message line."""
        @property
        def _llm_type(self):
            return "scripted"

        def bind_tools(self, tools, **kw):
            from langchain_core.utils.function_calling import convert_to_openai_tool
            kw.pop("tool_choice", None)
            return self.bind(tools=[convert_to_openai_tool(t) for t in tools], **kw)

        def _generate(self, messages, stop=None, run_manager=None, tools=None, **kw):
            text = " ".join(str(m.content) for m in messages)
            found = re.findall(r"\[\d{4}-\d{2}-\d{2}\][^\n\"\\]*", text)
            line = found[-1] if found else ""
            calls = []
            if tools:
                fn = next((t["function"] for t in tools if t["function"]["name"] == "Memory"),
                          tools[0]["function"])
                props = fn.get("parameters", {}).get("properties", {})
                args = {k: (line if v.get("type") == "string" else [] if v.get("type") == "array" else {})
                        for k, v in props.items()}
                calls = [{"name": fn["name"], "args": args, "id": "c1"}]
            return ChatResult(generations=[ChatGeneration(message=AIMessage(content="", tool_calls=calls))])
    return Scripted()


def run_langmem(scenario, model: str, fake: bool = False, workdir: str = None):
    from langmem import create_memory_manager
    mgr = create_memory_manager(_langchain_model(model, fake), enable_inserts=True, enable_updates=True,
                                enable_deletes=True)
    store = {}                                   # the manager returns new, updated and removed memories; keep the rest
    t0 = time.perf_counter()
    for l in lines(scenario):
        out = mgr.invoke({"messages": [{"role": "user", "content": l}], "existing": list(store.items())})
        for m in out:
            if type(m.content).__name__ == "RemoveDoc":
                store.pop(m.id, None)
            else:
                store[m.id] = m.content
    existing = list(store.items())
    ingest = time.perf_counter() - t0

    def text(c):
        return getattr(c, "content", None) or str(c)
    return {"memory": "\n".join("- " + text(c) for _, c in existing), "items": len(existing),
            "ingest_s": round(ingest, 3)}


# ---------------------------------------------------------------- Letta

def run_letta(scenario, model: str, fake: bool = False, workdir: str = None, base_url: str = "http://localhost:8283",
              embedding: str = None):
    """Requires a running Letta server (`letta server`, see README). Each scenario gets its own agent."""
    from letta_client import Letta
    client = Letta(base_url=base_url)
    emb = embedding or ("openai/text-embedding-3-small" if fake else os.environ.get("LETTA_EMBEDDING",
                                                                                      "letta/letta-free"))
    agent = client.agents.create(
        name=f"eval-{scenario['id']}-{int(time.time())}",
        model=("openai-proxy/fake" if fake else f"anthropic/{model}"), embedding=emb,
        memory_blocks=[{"label": "human", "value": "Colleagues at the company."},
                       {"label": "persona", "value": "I am the company's operations agent. I keep track of what "
                                                     "colleagues tell me so I can act on it later."}])
    t0 = time.perf_counter()
    for l in lines(scenario):
        client.agents.messages.create(agent_id=agent.id, messages=[{"role": "user", "content": l}])
    ingest = time.perf_counter() - t0
    blocks = client.agents.blocks.list(agent_id=agent.id)
    parts = [f"[{b.label}] {b.value}" for b in blocks]
    try:
        passages = client.agents.passages.list(agent_id=agent.id)
        parts += ["- " + p.text for p in passages]
    except Exception:
        pass
    try:
        client.agents.delete(agent_id=agent.id)
    except Exception:
        pass
    return {"memory": "\n".join(parts), "items": len(parts), "ingest_s": round(ingest, 3)}


SYSTEMS = {"mem0": run_mem0, "langmem": run_langmem, "letta": run_letta}
