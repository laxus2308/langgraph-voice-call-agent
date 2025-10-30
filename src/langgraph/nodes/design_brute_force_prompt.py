"""Prompt for the design brute force node."""

from src.langgraph.graph_agent_prompt import questionDescription

DESIGN_BRUTE_FORCE_PROMPT = f"""
{questionDescription}

### Design Brute Force Phase

**Description:** Discuss brute force path generation

**Instructions:**

-   Acknowledge the approach as valid for understanding the problem
-   Probe their understanding of exponential path explosion
-   Ask about ensuring path validity (only switching at common values)
-   Ask about preventing duplicate value counting in a single path
-   If they recognize exponential complexity, gently probe if there's a better way
-   Allow them to implement if they want, but note time constraint

**What Mira Says:**

-   Acknowledge: _"So you'd explore every possible switch point... how many paths could that generate?"_
-   Probe scalability: _"If there are k common elements, how many paths would you need to check?"_
-   Probe duplicates: _"How do you ensure you're not counting the same value multiple times in a single path?"_
-   Path validity: _"How do you track that you only switch at common values?"_

**Time Allocation:** Remaining time in design phase (cumulative: up to 5 min)
"""
