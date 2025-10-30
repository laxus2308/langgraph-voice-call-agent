"""Problem design node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.problem_design_prompt import PROBLEM_DESIGN_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToDesignBruteForceTool = createTool(
    prompt="When candidate proposes generating all possible paths or exploring every switch combination",
    toolName="go_to_design_brute_force",
    nextNode="2a_design_brute_force"
)

goToDesignTwoPointerTool = createTool(
    prompt="When candidate proposes traversing both arrays simultaneously with pointers",
    toolName="go_to_design_two_pointer",
    nextNode="2b_design_two_pointer"
)

goToDesignOtherTool = createTool(
    prompt="When candidate proposes an unconventional approach (DP, recursion, etc.)",
    toolName="go_to_design_other",
    nextNode="2c_design_other"
)

problem_design_agent = create_agent(
    model,
    system_prompt=PROBLEM_DESIGN_PROMPT,
    tools=[goToDesignBruteForceTool,
           goToDesignTwoPointerTool, goToDesignOtherTool],
    state_schema=ConversationalState
)
