"""Design two-pointer node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.design_two_pointer_prompt import DESIGN_TWO_POINTER_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToImplementationTwoPointerTool = createTool(
    prompt="When candidate wants to implement two-pointer approach",
    toolName="go_to_implementation_two_pointer",
    nextNode="3b_implementation_two_pointer"
)

goToDesignBruteForceTool = createTool(
    prompt="When candidate proposes generating all possible paths or exploring every switch combination",
    toolName="go_to_design_brute_force",
    nextNode="2a_design_brute_force"
)

goToDesignOtherTool = createTool(
    prompt="When candidate proposes an unconventional approach (DP, recursion, etc.)",
    toolName="go_to_design_other",
    nextNode="2c_design_other"
)

designTwoPointerAgent = create_agent(
    model,
    system_prompt=DESIGN_TWO_POINTER_PROMPT,
    tools=[goToImplementationTwoPointerTool,
           goToDesignBruteForceTool, goToDesignOtherTool],
    state_schema=ConversationalState
)
