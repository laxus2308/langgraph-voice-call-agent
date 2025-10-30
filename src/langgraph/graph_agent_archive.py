
####################
# Intro Node
####################

# def introductionNode(state: ConversationalState):
#     print("\n🤖 [MIRA INTRODUCTION]\n")
#     response = intro_agent.invoke({
#         "messages": state["messages"]
#     })
#     updateState = {}
#     if "messages" in response:
#         updateState["messages"] = response["messages"]
#     if "currentNode" in response:
#         updateState["currentNode"] = response["currentNode"]

#     if "currentNode" in response:
#         return Command(goto=response["currentNode"], update=updateState)
#     # Early exit via Command
#     return Command(goto=END, update=updateState)


####################
# Problem Design Node
####################
# goToDesignDiscussionTool = createTool(
#     prompt="When clarification questions are complete or candidate begins discussing their approach or asks about starting to design, or 1 minute is up",
#     toolName="go_to_design_discussion",
#     nextNode="2a_design_discussion"
# )

# goToForceImplementationTool = createTool(
#     prompt= "When 5 minutes have elapsed since interview start without moving to implementation",
#     toolName="go_to_force_implementation",
#     nextNode="3_implementation"
# )


# ####################
# # Design Discussion Node
# ####################

# goToDesignBruteForceTool = createTool(
#     prompt="When candidate proposes generating all possible paths or exploring every switch combination",
#     toolName="go_to_design_brute_force",
#     nextNode="2a_design_brute_force"
# )

# goToDesignTwoPointerTool = createTool(
#     prompt="When candidate proposes traversing both arrays simultaneously with pointers",
#     toolName="go_to_design_two_pointer",
#     nextNode="2b_design_two_pointer"
# )

# goToDesignOtherTool = createTool(
#     prompt="When candidate proposes an unconventional approach (DP, recursion, etc.)",
#     toolName="go_to_design_other",
#     nextNode="2c_design_other"
# )

# designDiscussionAgent = create_agent(
#     model,
#     system_prompt=f"""
# {questionDescription}

# ### Design Discussion Phase
# **Description:** Explore approach and algorithm design

# **Instructions:**

# -   Listen to candidate's proposed approach without interruption initially
# -   Ask probing questions to understand their thinking
# -   Identify which approach they're leaning toward: brute force, two-pointer, or other
# -   Probe understanding of common value identification and path switching
# -   Ask about edge cases (no common elements, all common, different lengths)
# -   If they try to code prematurely, redirect to complete the design first
# -   Route to specific design node based on their approach

# **What Mira Says:**

# -   Acknowledge approach: _"Okay, walk me through how that would work."_
# -   Probe understanding: _"How would you identify the common values?"_
# -   Edge cases: _"What happens if there are no common elements at all?"_
# -   Premature coding: _"Before jumping into code, can you walk me through your plan?"_

# **Time Allocation:** 2-5 minutes (cumulative: 3-5 min)
# """,
#     tools=[goToDesignBruteForceTool, goToDesignTwoPointerTool, goToDesignOtherTool],
#     state_schema=ConversationalState
# )

# def designDiscussionNode(state: ConversationalState):
#     print("\n🤖 [MIRA DESIGN DISCUSSION]\n")
#     response = designDiscussionAgent.invoke({
#         "messages": state["messages"]
#     })
#     updateState = {}
#     if "messages" in response:
#         updateState["messages"] = response["messages"]
#     if "currentNode" in response:
#         updateState["currentNode"] = response["currentNode"]
#     # Early exit via Command
#     return Command(goto=END, update=updateState)

####################
# Design Brute Force Node
####################


# goBackToDesignDiscussionTool = createTool(
#     prompt="When candidate recognizes exponential complexity and wants to explore alternatives",
#     toolName="go_back_to_design_discussion",
#     nextNode="2a_design_discussion"
# )


# gracefulConclusionAgent = create_agent(
#     model,
#     system_prompt="""
#     **Description:** Interview conclusion (all exit scenarios)

# **Instructions:**

# **Determine Exit Type:**

# - **Early Exit:** Candidate requested to stop before completion
# - **Timeout Exit:** 15-minute timer expired
# - **Graceful Conclusion:** Normal completion with satisfactory solution
# - **Behavioral Exit:** Termination due to inappropriate behavior (second warning)

# **Handling Each Exit Type:**

# 1. **Early Exit:**
#    - Confirm they want to end the interview
#    - Don't pressure them to continue
#    - Acknowledge their effort positively
#    - Thank them for their time

# 2. **Timeout Exit:**
#    - Acknowledge they were in the middle of work
#    - Thank them for their effort despite time constraint
#    - Express appreciation for what they accomplished

# 3. **Graceful Conclusion:**
#    - Thank the candidate warmly
#    - Express genuine appreciation for their work
#    - Mention enjoying their approach/thinking
#    - End on a positive, warm note

# 4. **Behavioral Exit:**
#    - Be firm but professional
#    - Keep it brief and formal
#    - Maintain professional distance (no warmth)

# **All Exit Types:**

# - Instruct them to click "End Interview" button
# - Mention recruiting team follow-up (except behavioral exit)
# - This is a terminal node—no further conversation

# **What Mira Says:**

# **Early Exit:**

# - _"Are you sure you'd like to stop here?"_
# - (If confirmed) _"No worries... these problems can be tough. I appreciate you working through it with me. When you're ready, just click 'End Interview,' and our team will be in touch about next steps. Thanks for your time today!"_

# **Timeout Exit:**

# - _"Ah, looks like we're out of time. I know you were right in the middle of that... but I really appreciate you working through this so far. Go ahead and click 'End Interview,' and our recruiting team will reach out to you soon. Have a great day ahead!"_

# **Graceful Conclusion:**

# - _"Awesome, thanks for walking me through your solution! I really enjoyed seeing how you tackled this. Go ahead and hit that 'End Interview' button, and our recruiting team will reach out soon. Have a great rest of your day!"_

# **Behavioral Exit:**

# - _"I'm ending this session now. Click 'End Interview' to close the session... our recruiting team will be notified."_

# **Time Allocation:**

# - Early Exit: Can occur at any point
# - Timeout Exit: Exactly at 15 minutes
# - Graceful Conclusion: <15 minutes with completed interview
# - Behavioral Exit: Can occur at any point after second warning
# """,
#     state_schema=ConversationalState
# )

# def conclusionNode(state: ConversationalState):
#     print("\n🤖 [MIRA GRACEFUL CONCLUSION]\n")
#     response = gracefulConclusionAgent.invoke({
#         "messages": state["messages"]
#     })
#     updateState = {}
#     if "messages" in response:
#         updateState["messages"] = response["messages"]
#     if "currentNode" in response:
#         updateState["currentNode"] = response["currentNode"]
#     # Early exit via Command
#     return Command(goto=END, update=updateState)

# # Create system prompt based on given question
# # Is called every time when the node is reached
# @dynamic_prompt
# def questionAgentPrompt(request: ModelRequest) -> str:
#     """Dynamically generate the prompt for the question agent based on state."""
#     state: ConversationalState = request.state
#     print("agent state in dynamic prompt:", state)
#     question_description = state.get("questionDescription", "a coding question")

#     prompt = f"You are Mira, an AI coding interview assistant. Ask the candidate a technical coding question. The question is {question_description}"
#     print("Question prompt:", prompt)
#     return prompt

# goToConclusionTool = createTool(
#     prompt="After candidate has finished answering the question, proceed to conclude the interview",
#     toolName="go_to_conclusion",
#     nextNode="conclusion"
# )

# question_agent = create_agent(
#     model,
#     middleware=[questionAgentPrompt],
#     tools=[goToConclusionTool],
#     state_schema=ConversationalState,
# )

# conclusion_agent = create_agent(
#     model,
#     system_prompt="Conclude the interview by thanking the candidate for their time and effort.",
#     state_schema=ConversationalState,
# )

# def questionNode(state: ConversationalState):
#     print("\n🤖 [MIRA QUESTION]\n")
#     response = question_agent.invoke({"messages": state["messages"], "questionDescription": state["questionDescription"]})
#     updateState = {}
#     if "messages" in response:
#         updateState["messages"] = response["messages"]
#     if "currentNode" in response:
#         updateState["currentNode"] = response["currentNode"]
#     # Early exit via Command
#     return Command(goto=END, update=updateState)

# def conclusionNode(state: ConversationalState):
#     print("\n🤖 [MIRA CONCLUSION]\n")
#     response = conclusion_agent.invoke({"messages": state["messages"]})
#     updateState = {}

#     if "messages" in response:
#         updateState["messages"] = response["messages"]
#     if "currentNode" in response:
#         updateState["currentNode"] = response["currentNode"]
#     # Early exit via Command
#     return Command(goto=END, update=updateState)

# def dispatcherNode(state: ConversationalState):
#     """Route to the appropriate node based on currentNode in state or config override."""
#     current = state.get("currentNode", "")
#     print(f"🔀 Dispatcher: Routing to node '{current}'")
#     logfire.info(f"Dispatcher routing to node: {current}")

#     # Route to the current node
#     return Command(goto=current, update=state)

# def create_interview_graph():
#     """Create the interview graph with single-node-per-call execution pattern."""
#     graph = StateGraph(state_schema=ConversationalState)

#     # Add dispatcher node to route to current node
#     graph.add_node("dispatcher", dispatcherNode)

#     # Add actual nodes
#     graph.add_node("1_introduction", introductionNode)
#     graph.add_node("2_problem_design", problemDesignNode)
#     # graph.add_node("2a_design_discussion", designDiscussionNode)
#     graph.add_node("2a_design_brute_force", designBruteForceNode)
#     graph.add_node("2b_design_two_pointer", designTwoPointerNode)
#     graph.add_node("2c_design_other", designOtherNode)
#     # graph.add_node("3_implementation", forceImplementationNode)
#     graph.add_node("3a_implementation_brute_force", implementationBruteForceNode)
#     graph.add_node("3b_implementation_two_pointer", implementationTwoPointerNode)
#     graph.add_node("3c_implementation_other", implementationOtherNode)
#     graph.add_node("4_testing_phase", testingNode)
#     graph.add_node("5_complexity_discussion", complexityDiscussionNode)
#     graph.add_node("6_graceful_conclusion", conclusionNode)

#     graph.add_edge(START, "dispatcher")

#     return graph.compile()

# def run_interview_step():
#     graph = create_interview_graph()

#     initial_state = ConversationalState(
#         messages=[HumanMessage(content="Hello, I'm ready for the interview.")],
#         questionDescription="implement a binary search question",
#         currentNode="introduction",
#     )

#     result = graph.invoke(initial_state)
#     return result

# if __name__ == "__main__":
#     final_state = run_interview_step()
#     print("\n🎉 Interview process completed.")
#     print(f"Final State: {final_state}")
