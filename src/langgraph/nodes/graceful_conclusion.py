"""Graceful conclusion node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.nodes.graceful_conclusion_prompt import GRACEFUL_CONCLUSION_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

gracefulConclusionAgent = create_agent(
    model,
    system_prompt=GRACEFUL_CONCLUSION_PROMPT,
    state_schema=ConversationalState
)
