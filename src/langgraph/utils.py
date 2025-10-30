import logfire
import os

from typing import Annotated
from langchain.tools import tool, InjectedToolCallId
from langchain_core.messages import ToolMessage

from langgraph.types import Command

from dotenv import load_dotenv

load_dotenv()
# Define allowed transitions (adjacency map) for reachability validation
# ALLOWED_TRANSITIONS = {
#     "introduction": ["question"],
#     "question": ["conclusion"],
#     "conclusion": []  # Terminal node
# }


load_dotenv(dotenv_path=".env")
logfire.configure(
    token=os.getenv("LOGFIRE_WRITE_TOKEN"),
    environment=os.getenv("LOGFIRE_ENVIRONMENT"),
    service_name="langgraph-test",
    scrubbing=False
)


def createTool(prompt, toolName, nextNode):
    @tool(description=prompt, name_or_callable=toolName)
    def custom_tool(
        tool_call_id: Annotated[str, InjectedToolCallId],
    ):
        print(f"🔀 Proceeding to next node: {nextNode}")
        logfire.info(
            f"Tool '{toolName}' called. Transitioning to node '{nextNode}'.")
        return Command(
            # goto=nextNode,
            update={
                "currentNode": nextNode,
                "messages": [ToolMessage("", tool_call_id=tool_call_id)]
            }
        )
    return custom_tool
