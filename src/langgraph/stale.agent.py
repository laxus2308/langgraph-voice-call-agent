from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.types import interrupt

load_dotenv()

# In-memory storage for todos
todos = []

# Define the state structure for the graph
class GraphState(TypedDict):
    """State that gets passed between nodes."""
    messages: Annotated[list, add_messages]  # Conversation history
    current_todos: list  # Current todo list
    last_action: str  # Last action performed

# Define Todo type
class Todo(TypedDict):
    id: int
    task: str
    completed: bool

# Tool definitions
def add_todo(task: str) -> str:
    """Add a new task to the todo list.
    
    Args:
        task: The task to add to the todo list
        
    Returns:
        Confirmation message
    """
    global todos
    todo_id = len(todos) + 1
    new_todo = {"id": todo_id, "task": task, "completed": False}
    todos.append(new_todo)
    return f"Added todo #{todo_id}: {task}"

def list_todos() -> str:
    """List all todos in the todo list.
    
    Returns:
        Formatted list of todos
    """
    global todos
    if not todos:
        return "No todos found."
    
    result = "Here's your todo list:\n"
    for todo in todos:
        status = "✅" if todo["completed"] else "⬜️"
        result += f"{status} {todo['id']}. {todo['task']}\n"
    return result

def complete_todo(todo_id: int) -> str:
    """Mark a todo as completed.
    
    Args:
        todo_id: The ID of the todo to mark as complete
        
    Returns:
        Confirmation message
    """
    global todos
    for todo in todos:
        if todo["id"] == todo_id:
            todo["completed"] = True
            return f"Marked todo #{todo_id} as completed."
    return f"Todo with ID {todo_id} not found."

def delete_todo(todo_id: int) -> str:
    """Delete a todo from the list.
    
    Args:
        todo_id: The ID of the todo to delete
        
    Returns:
        Confirmation message
    """
    global todos
    
    # First find the todo item
    todo_to_delete = None
    for todo in todos:
        if todo["id"] == todo_id:
            todo_to_delete = todo
            break
    
    if not todo_to_delete:
        return f"Todo with ID {todo_id} not found."
    
    # Ask for confirmation before deletion
    confirmation = interrupt(f"Are you sure you want to delete todo #{todo_id}: '{todo_to_delete['task']}'? (yes/no)")
    
    # Process based on confirmation - handle both string and list responses
    # Convert confirmation to string if it's a list or other type
    confirmation_str = str(confirmation)
    if isinstance(confirmation, list) and len(confirmation) > 0:
        confirmation_str = str(confirmation[0])
    
    if confirmation_str.lower() in ["yes", "y", "true"]:
        for i, todo in enumerate(todos):
            if todo["id"] == todo_id:
                del todos[i]
                return f"Deleted todo #{todo_id}."
    else:
        return f"Deletion of todo #{todo_id} cancelled."
    
# Create tools list
tools = [
    add_todo,
    list_todos,
    complete_todo,
    delete_todo,
]

    
# ============================================================================
# MULTI-NODE LANGGRAPH WITH STREAMING
# ============================================================================

# Node 1: Enter Graph - Simple print and return state
def enter_graph_node(state: GraphState) -> GraphState:
    """Enter the graph and return state unchanged."""
    print("\n🔵 [ENTER GRAPH NODE] Entering the graph...")
    return state

# Node 2: Agent - Invokes the agent with tools
def agent_node(state: GraphState) -> GraphState:
    """Execute agent operations with tools."""
    print("\n🟢 [AGENT NODE] Starting agent with tools...")
    
    messages = state["messages"]
    last_message = messages[-1] if messages else None
    
    print(f"   📋 Current message count: {len(messages)}")
    
    # Get current todos for context
    current_todos = list_todos()
    state["current_todos"] = current_todos
    print(f"   📝 Current todos count: {len(current_todos)}")
    
    # Initialize LLM with tools
    llm = ChatOpenAI(model="gpt-4o-mini", streaming=True)
    llm_with_tools = llm.bind_tools(tools)
    print("   🤖 LLM initialized with tools (gpt-4o-mini)")
    
    # Build context message
    context_msg = SystemMessage(
        content=f"""You are a helpful voice AI assistant that manages todo lists.
        
        Current todos: {current_todos}
        
        Use the available tools to manage todos. Respond naturally to the user."""
    )
    
    # Stream LLM response with tools
    print("   🔄 Streaming LLM response with tools...")
    response = llm_with_tools.ainvoke([context_msg] + messages)
    
    print(f"   💬 LLM Response: {response.content[:100] if response.content else 'Tool calls only'}...")
    
    # Handle tool calls
    if response.tool_calls:
        print(f"   � Tool calls detected: {len(response.tool_calls)}")
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            print(f"   🛠️  Calling tool: {tool_name} with args: {tool_args}")
            
            if tool_name == "add_todo":
                result = add_todo.invoke(tool_args)
            elif tool_name == "list_todos":
                result = list_todos.invoke({})
            elif tool_name == "complete_todo":
                result = complete_todo.invoke(tool_args)
            elif tool_name == "delete_todo":
                result = delete_todo.invoke(tool_args)
            else:
                result = "Unknown tool called."
            
            print(f"   ✅ Tool result: {result}")
            # Add tool result as AI message
            state["messages"].append(AIMessage(content=str(result)))
    else:
        # No tool calls, add the response content
        if response.content:
            state["messages"].append(AIMessage(content=response.content))
    
    state["last_action"] = "processed_request"
    
    print("   ✅ Agent complete")
    return state

# ============================================================================
# BUILD THE GRAPH
# ============================================================================

def create_todo_graph():
    """Create a multi-node LangGraph with streaming."""
    print("\n🏗️  [GRAPH BUILDER] Creating multi-node graph...")
    
    # Create the graph
    workflow = StateGraph(GraphState)
    print("   ✓ StateGraph initialized")
    
    # Add nodes
    workflow.add_node("enter_graph", enter_graph_node)
    print("   ✓ Added node: enter_graph")
    
    workflow.add_node("agent", agent_node)
    print("   ✓ Added node: agent")
    
    # Add edges
    workflow.add_edge(START, "enter_graph")
    print("   ✓ Added edge: START → enter_graph")
    
    workflow.add_edge("enter_graph", "agent")
    print("   ✓ Added edge: enter_graph → agent")
    
    workflow.add_edge("agent", END)
    print("   ✓ Added edge: agent → END")
    
    compiled = workflow.compile()
    print("   ✅ Graph compiled successfully with persistence!\n")
    
    return compiled

# Create the compiled graph
agent = create_todo_graph()