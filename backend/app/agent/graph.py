"""
LangGraph state machine for the agent workflow.
"""
from langgraph.graph import StateGraph, END
from .state import AgentState
from .nodes import router_node, tool_executor_node, synthesizer_node


def create_agent_graph():
    """
    Creates and compiles the LangGraph state machine.
    
    The graph follows this flow:
    START -> router_node -> tool_executor_node -> synthesizer_node -> END
    """
    # Create the graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("router", router_node)
    workflow.add_node("tool_executor", tool_executor_node)
    workflow.add_node("synthesizer", synthesizer_node)
    
    # Define edges
    workflow.set_entry_point("router")
    workflow.add_edge("router", "tool_executor")
    workflow.add_edge("tool_executor", "synthesizer")
    workflow.add_edge("synthesizer", END)
    
    # Compile the graph
    app = workflow.compile()
    
    return app


# Create the compiled graph
agent_graph = create_agent_graph()
