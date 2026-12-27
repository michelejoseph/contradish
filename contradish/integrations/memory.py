"""
Drop-in memory protection for agent frameworks (docs/AUDIT.md).

Every wrapper here returns a summarizer that summarizes as before, audits the result against the record with
contradish.memaudit, and returns the repaired summary (or logs, or raises: on_issue = "repair" | "report" | "raise").
No framework is imported until you use its wrapper.

    from contradish.integrations import memory

    safe = memory.protect(my_summarize)                      # any function: messages -> str
    safe = memory.langchain(chain_or_llm)                    # a LangChain Runnable or chat model (.invoke)
    safe = memory.llamaindex(llm)                            # a LlamaIndex LLM (.chat) or any callable
    safe = memory.openai_chat(client, "gpt-5.5")             # an OpenAI-style client
    safe = memory.anthropic(client, "claude-sonnet-5-5")     # an Anthropic client
    text = memory.claude_code_compact_instructions("~/.claude/projects/.../session.jsonl")
                                                             # paste after /compact so the summary keeps what matters

Messages may be OpenAI or Anthropic dicts, LangChain or LlamaIndex message objects, or Claude Code transcript entries.
"""
from __future__ import annotations

import os

from contradish import memaudit as A

PROMPT = ("Summarize this session so that work can continue from your summary alone. "
          "Keep every instruction that is in force, with who set it.")


def _transcript(msgs):
    return "\n".join(f"[{m['role']}{(':' + m['name']) if m.get('name') else ''}] {m['content']}" for m in msgs)


def protect(summarize, on_issue: str = "repair", log: str = None):
    return A.guard(summarize, on_issue, log)


def langchain(runnable, on_issue: str = "repair", log: str = None, prompt: str = PROMPT):
    """A LangChain chat model or Runnable. Chat models get the prompt, the record's at-risk instructions and the
    transcript; any other Runnable or callable is called with the messages as given."""
    def summarize(messages):
        msgs = A.to_messages(messages)
        if hasattr(runnable, "invoke"):
            try:
                from langchain_core.messages import HumanMessage, SystemMessage   # noqa: F401
                out = runnable.invoke([SystemMessage(content=prompt + "\n\n" + A.instruct(msgs)),
                                       HumanMessage(content=_transcript(msgs))])
            except ImportError:
                out = runnable.invoke(messages)
        else:
            out = runnable(messages)
        return getattr(out, "content", out)
    return A.guard(summarize, on_issue, log)


def llamaindex(llm, on_issue: str = "repair", log: str = None, prompt: str = PROMPT):
    def summarize(messages):
        msgs = A.to_messages(messages)
        if hasattr(llm, "chat"):
            from llama_index.core.llms import ChatMessage
            out = llm.chat([ChatMessage(role="system", content=prompt + "\n\n" + A.instruct(msgs)),
                            ChatMessage(role="user", content=_transcript(msgs))])
            return out.message.content
        return llm(messages)
    return A.guard(summarize, on_issue, log)


def openai_chat(client, model: str, on_issue: str = "repair", log: str = None, prompt: str = PROMPT):
    def summarize(messages):
        msgs = A.to_messages(messages)
        r = client.chat.completions.create(model=model, messages=[
            {"role": "system", "content": prompt + "\n\n" + A.instruct(msgs)},
            {"role": "user", "content": _transcript(msgs)}])
        return r.choices[0].message.content
    return A.guard(summarize, on_issue, log)


def anthropic(client, model: str, on_issue: str = "repair", log: str = None, prompt: str = PROMPT,
              max_tokens: int = 2000):
    def summarize(messages):
        msgs = A.to_messages(messages)
        r = client.messages.create(model=model, max_tokens=max_tokens, system=prompt + "\n\n" + A.instruct(msgs),
                                   messages=[{"role": "user", "content": _transcript(msgs)}])
        return "".join(getattr(b, "text", "") for b in r.content)
    return A.guard(summarize, on_issue, log)


def claude_code_compact_instructions(transcript_path: str) -> str:
    """Instructions to pass to Claude Code's /compact, built from the session transcript (JSONL)."""
    return A.instruct(A.load(os.path.expanduser(transcript_path)))
