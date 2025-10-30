"""Introduction node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.introduction_prompt import INTRODUCTION_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToProblemDesignTool = createTool(
    prompt="When candidate confirms readiness or indicates they're ready to begin, or the time allocated is up.",
    toolName="go_to_2_problem_design",
    nextNode="2_problem_design"
)

intro_agent = create_agent(
    model,
    system_prompt=INTRODUCTION_PROMPT,
    tools=[goToProblemDesignTool],
    state_schema=ConversationalState
)
