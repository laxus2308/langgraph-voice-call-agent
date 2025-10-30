"""Testing node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.testing_prompt import TESTING_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToComplexityDiscussionTool = createTool(
    prompt="When tests pass and candidate seems satisfied",
    toolName="go_to_complexity_discussion",
    nextNode="5_complexity_discussion"
)

testingAgent = create_agent(
    model,
    system_prompt=TESTING_PROMPT,
    tools=[goToComplexityDiscussionTool],
    state_schema=ConversationalState
)
