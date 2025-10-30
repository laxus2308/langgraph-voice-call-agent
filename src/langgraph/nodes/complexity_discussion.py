"""Complexity discussion node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.complexity_discussion_prompt import COMPLEXITY_DISCUSSION_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToGracefulConclusionTool = createTool(
    prompt="When candidate has discussed time and space complexity and is ready to conclude or when 15 minutes have elapsed during discussion",
    toolName="go_to_graceful_conclusion",
    nextNode="6_graceful_conclusion",
)

complexityDiscussionAgent = create_agent(
    model,
    system_prompt=COMPLEXITY_DISCUSSION_PROMPT,
    tools=[goToGracefulConclusionTool],
    state_schema=ConversationalState
)
