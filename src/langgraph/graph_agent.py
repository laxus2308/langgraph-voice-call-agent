import logfire
import os

from dotenv import load_dotenv

from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

from src.langgraph.types import ConversationalState
from src.langgraph.nodes.introduction import intro_agent
from src.langgraph.nodes.problem_design import problem_design_agent
from src.langgraph.nodes.design_brute_force import designBruteForceAgent
from src.langgraph.nodes.design_two_pointer import designTwoPointerAgent
from src.langgraph.nodes.design_other import designOtherAgent
from src.langgraph.nodes.implementation_brute_force import implementationBruteForceAgent
from src.langgraph.nodes.implementation_two_pointer import implementationTwoPointerAgent
from src.langgraph.nodes.implementation_other import implementationOtherAgent
from src.langgraph.nodes.testing import testingAgent
from src.langgraph.nodes.complexity_discussion import complexityDiscussionAgent
from src.langgraph.nodes.graceful_conclusion import gracefulConclusionAgent

load_dotenv()

load_dotenv(dotenv_path=".env")
logfire.configure(
    token=os.getenv("LOGFIRE_WRITE_TOKEN"),
    environment=os.getenv("LOGFIRE_ENVIRONMENT"),
    service_name="langgraph-test",
    scrubbing=False
)

# Agent registry mapping node names to agent instances
agents = {
    "1_introduction": intro_agent,
    "2_problem_design": problem_design_agent,
    "2a_design_brute_force": designBruteForceAgent,
    "2b_design_two_pointer": designTwoPointerAgent,
    "2c_design_other": designOtherAgent,
    "3a_implementation_brute_force": implementationBruteForceAgent,
    "3b_implementation_two_pointer": implementationTwoPointerAgent,
    "3c_implementation_other": implementationOtherAgent,
    "4_testing_phase": testingAgent,
    "5_complexity_discussion": complexityDiscussionAgent,
    "6_graceful_conclusion": gracefulConclusionAgent
}


def createNode(node: str):
    def nodeFunction(state: ConversationalState):
        agent = agents.get(node)
        if not agent:
            raise ValueError(f"Unknown node: {node}")
        print(f"\n🤖 [MIRA {node.upper()}]\n")
        print(f"state before invoking agent: {state}\n")
        response = agent.invoke({
            "messages": state["messages"]
        })
        updateState = {}
        if "messages" in response:
            updateState["messages"] = response["messages"]
            print("response: ", response["messages"])
        if "currentNode" in response:
            updateState["currentNode"] = response["currentNode"]

        if "currentNode" in response:
            return Command(goto=response["currentNode"], update=updateState)
        else:
            # Early exit via Command
            return Command(goto=END, update=updateState)
    return nodeFunction


def dispatcherNode(state: ConversationalState):
    """Route to the appropriate node based on currentNode in state or config override."""
    current = state.get("currentNode", "")
    print(f"🔀 Dispatcher: Routing to node '{current}'")
    logfire.info(f"Dispatcher routing to node: {current}")

    # Route to the current node
    return Command(goto=current, update=state)


introductionNode = createNode("1_introduction")
problemDesignNode = createNode("2_problem_design")
designBruteForceNode = createNode("2a_design_brute_force")
designTwoPointerNode = createNode("2b_design_two_pointer")
designOtherNode = createNode("2c_design_other")
implementationBruteForceNode = createNode("3a_implementation_brute_force")
implementationTwoPointerNode = createNode("3b_implementation_two_pointer")
implementationOtherNode = createNode("3c_implementation_other")
testingNode = createNode("4_testing_phase")
complexityDiscussionNode = createNode("5_complexity_discussion")
gracefulConclusionNode = createNode("6_graceful_conclusion")


def create_interview_graph():
    """Create the interview graph with single-node-per-call execution pattern."""
    graph = StateGraph(state_schema=ConversationalState)

    # Add dispatcher node to route to current node
    graph.add_node("dispatcher", dispatcherNode)

    # Add actual nodes
    graph.add_node("1_introduction", introductionNode)
    graph.add_node("2_problem_design", problemDesignNode)
    # graph.add_node("2a_design_discussion", designDiscussionNode)
    graph.add_node("2a_design_brute_force", designBruteForceNode)
    graph.add_node("2b_design_two_pointer", designTwoPointerNode)
    graph.add_node("2c_design_other", designOtherNode)
    # graph.add_node("3_implementation", forceImplementationNode)
    graph.add_node("3a_implementation_brute_force",
                   implementationBruteForceNode)
    graph.add_node("3b_implementation_two_pointer",
                   implementationTwoPointerNode)
    graph.add_node("3c_implementation_other", implementationOtherNode)
    graph.add_node("4_testing_phase", testingNode)
    graph.add_node("5_complexity_discussion", complexityDiscussionNode)
    graph.add_node("6_graceful_conclusion", gracefulConclusionNode)

    graph.add_edge(START, "dispatcher")

    return graph.compile()
