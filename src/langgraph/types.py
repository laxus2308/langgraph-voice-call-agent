
from typing import Annotated
from langchain.agents.middleware.types import AgentState
from langgraph.graph.message import add_messages


class ConversationalState(AgentState):
    """State that gets passed between nodes."""
    messages: Annotated[list, add_messages]  # Conversation history
    questionDescription: str  # Description of the coding question
    currentNode: str  # Current node to execute
