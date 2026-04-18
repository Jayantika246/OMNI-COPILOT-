"""
Agent state definition for LangGraph.
"""
from typing import TypedDict, Optional, List, Dict, Any


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    query: str
    user_id: int
    filter: Optional[str]
    selected_tools: List[str]
    tool_results: Dict[str, Any]
    final_response: str
    sources: List[Dict[str, Any]]
