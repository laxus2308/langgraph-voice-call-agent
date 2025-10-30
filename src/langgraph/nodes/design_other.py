"""Design other node and agent."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.langgraph.types import ConversationalState
from src.langgraph.utils import createTool
from src.langgraph.nodes.design_other_prompt import DESIGN_OTHER_PROMPT

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

goToImplementationOtherTool = createTool(
    prompt="hen candidate wants to implement their approach (viable or needs to see it fail)",
    toolName="go_to_implementation_other",
    nextNode="3c_implementation_other"
)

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

designOtherAgent = create_agent(
    model,
    system_prompt=DESIGN_OTHER_PROMPT,
    tools=[goToImplementationOtherTool,
           goToDesignBruteForceTool, goToDesignTwoPointerTool],
    state_schema=ConversationalState
)
