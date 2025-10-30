"""Design brute force node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.design_brute_force_prompt import DESIGN_BRUTE_FORCE_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToImplementationBruteForceTool = createTool(
    prompt="When candidate wants to implement brute force approach",
    toolName="go_to_implementation_brute_force",
    nextNode="3a_implementation_brute_force"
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

designBruteForceAgent = create_agent(
    model,
    system_prompt=DESIGN_BRUTE_FORCE_PROMPT,
    tools=[goToImplementationBruteForceTool,
           goToDesignTwoPointerTool, goToDesignOtherTool],
    state_schema=ConversationalState
)
