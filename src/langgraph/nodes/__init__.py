"""Node modules for the interview graph."""

from src.langgraph.nodes.introduction import intro_agent, goToProblemDesignTool
from src.langgraph.nodes.problem_design import (
    problem_design_agent,
    goToDesignBruteForceTool,
    goToDesignTwoPointerTool,
    goToDesignOtherTool
)
from src.langgraph.nodes.design_brute_force import (
    designBruteForceAgent,
    goToImplementationBruteForceTool as goToImplementationBruteForceFromBrute
)
from src.langgraph.nodes.design_two_pointer import (
    designTwoPointerAgent,
    goToImplementationTwoPointerTool as goToImplementationTwoPointerFromDesign
)
from src.langgraph.nodes.design_other import (
    designOtherAgent,
    goToImplementationOtherTool as goToImplementationOtherFromDesign
)
from src.langgraph.nodes.implementation_brute_force import (
    implementationBruteForceAgent,
    goToTestingTool as goToTestingFromBrute
)
from src.langgraph.nodes.implementation_two_pointer import (
    implementationTwoPointerAgent,
    goToTestingTool as goToTestingFromTwoPointer
)
from src.langgraph.nodes.implementation_other import (
    implementationOtherAgent,
    goToTestingTool as goToTestingFromOther
)
from src.langgraph.nodes.testing import (
    testingAgent,
    goToComplexityDiscussionTool
)
from src.langgraph.nodes.complexity_discussion import (
    complexityDiscussionAgent,
    goToGracefulConclusionTool
)
from src.langgraph.nodes.graceful_conclusion import gracefulConclusionAgent

__all__ = [
    'intro_agent',
    'problem_design_agent',
    'designBruteForceAgent',
    'designTwoPointerAgent',
    'designOtherAgent',
    'implementationBruteForceAgent',
    'implementationTwoPointerAgent',
    'implementationOtherAgent',
    'testingAgent',
    'complexityDiscussionAgent',
    'gracefulConclusionAgent',
]
