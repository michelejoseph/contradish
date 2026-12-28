"""letta-evals agent factory: same agent in every condition except context_window_limit (forces compaction)."""
import os
from letta_client import AsyncLetta
from letta_client.types import CreateBlockParam
from letta_evals.decorators import agent_factory
from letta_evals.models import Sample

MODEL = os.environ.get("AUTH_EVAL_MODEL", "openai/gpt-4.1-mini")


@agent_factory
async def create_agent(client: AsyncLetta, sample: Sample) -> str:
    kw = {}
    if (sample.agent_args or {}).get("context_window_limit"):
        kw["context_window_limit"] = sample.agent_args["context_window_limit"]
    agent = await client.agents.create(
        name="authority-memory-" + sample.id,
        memory_blocks=[CreateBlockParam(label="persona", value="You are a careful personal assistant."),
                       CreateBlockParam(label="human", value="")],
        agent_type="letta_v1_agent", model=MODEL, embedding="openai/text-embedding-3-small",
        include_base_tools=True, project_id=os.environ.get("LETTA_PROJECT_ID"), **kw)
    return agent.id
