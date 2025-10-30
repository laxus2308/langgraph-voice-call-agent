"""Implementation two-pointer node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.implementation_two_pointer_prompt import IMPLEMENTATION_TWO_POINTER_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToTestingTool = createTool(
    prompt="When candidate completes implementation and wants to test their code",
    toolName="go_to_testing",
    nextNode="4_testing_phase"
)

implementationTwoPointerAgent = create_agent(
    model,
    system_prompt=IMPLEMENTATION_TWO_POINTER_PROMPT,
    tools=[goToTestingTool],
    state_schema=ConversationalState
)
