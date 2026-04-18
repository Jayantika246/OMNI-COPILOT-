"""
Property-based tests for filter functionality

**Feature: omni-copilot, Property 48: Filter enforcement in routing**
**Validates: Requirements 11.4**
"""

import pytest
from hypothesis import given, strategies as st, settings
from app.agent.state import AgentState
from app.agent.nodes import router_node


@settings(deadline=None)  # Disable deadline for LLM calls
@given(
    query=st.text(min_size=1, max_size=100),
    filter_pref=st.sampled_from(["all", "docs", "mail", "calendar", None])
)
def test_property_48_filter_enforcement_in_routing(query, filter_pref):
    """
    Property 48: Filter enforcement in routing
    For any filter preference received by the Router Node, 
    the Agent should restrict tool selection to the specified integration.
    Validates: Requirements 11.4
    """
    # Create initial state
    state: AgentState = {
        "query": query,
        "user_id": 1,
        "filter": filter_pref,
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    # Run router node
    result_state = router_node(state)
    
    # Define filter to tools mapping
    filter_tool_map = {
        "docs": ["drive_search", "notion_search"],
        "mail": ["gmail_search"],
        "calendar": ["calendar_fetch"],
        "all": ["drive_search", "gmail_search", "calendar_fetch", "notion_search", "slack_search"],
        None: ["drive_search", "gmail_search", "calendar_fetch", "notion_search", "slack_search"]
    }
    
    # Get expected allowed tools
    allowed_tools = filter_tool_map.get(filter_pref, filter_tool_map["all"])
    
    # Verify all selected tools are within the allowed set
    selected_tools = result_state["selected_tools"]
    for tool in selected_tools:
        assert tool in allowed_tools, (
            f"Tool '{tool}' should not be selected with filter '{filter_pref}'. "
            f"Allowed tools: {allowed_tools}"
        )
    
    # Verify at least some tools are selected (unless query is very short)
    if len(query.strip()) > 3:
        assert len(selected_tools) > 0, "Router should select at least one tool for valid queries"


def test_filter_docs_restricts_to_drive_and_notion():
    """
    Test that 'docs' filter restricts to drive and notion tools only
    """
    state: AgentState = {
        "query": "find my documents about project planning",
        "user_id": 1,
        "filter": "docs",
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    result_state = router_node(state)
    selected_tools = result_state["selected_tools"]
    
    # All selected tools should be drive_search or notion_search
    allowed = ["drive_search", "notion_search"]
    for tool in selected_tools:
        assert tool in allowed, f"Tool {tool} should not be selected with 'docs' filter"
    
    # Should not select gmail, calendar, or slack
    forbidden = ["gmail_search", "calendar_fetch", "slack_search"]
    for tool in forbidden:
        assert tool not in selected_tools, f"Tool {tool} should not be selected with 'docs' filter"


def test_filter_mail_restricts_to_gmail():
    """
    Test that 'mail' filter restricts to gmail tool only
    """
    state: AgentState = {
        "query": "show me emails from last week",
        "user_id": 1,
        "filter": "mail",
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    result_state = router_node(state)
    selected_tools = result_state["selected_tools"]
    
    # All selected tools should be gmail_search
    allowed = ["gmail_search"]
    for tool in selected_tools:
        assert tool in allowed, f"Tool {tool} should not be selected with 'mail' filter"
    
    # Should not select drive, calendar, notion, or slack
    forbidden = ["drive_search", "calendar_fetch", "notion_search", "slack_search"]
    for tool in forbidden:
        assert tool not in selected_tools, f"Tool {tool} should not be selected with 'mail' filter"


def test_filter_calendar_restricts_to_calendar():
    """
    Test that 'calendar' filter restricts to calendar tool only
    """
    state: AgentState = {
        "query": "what meetings do I have tomorrow",
        "user_id": 1,
        "filter": "calendar",
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    result_state = router_node(state)
    selected_tools = result_state["selected_tools"]
    
    # All selected tools should be calendar_fetch
    allowed = ["calendar_fetch"]
    for tool in selected_tools:
        assert tool in allowed, f"Tool {tool} should not be selected with 'calendar' filter"
    
    # Should not select drive, gmail, notion, or slack
    forbidden = ["drive_search", "gmail_search", "notion_search", "slack_search"]
    for tool in forbidden:
        assert tool not in selected_tools, f"Tool {tool} should not be selected with 'calendar' filter"


def test_filter_all_allows_all_tools():
    """
    Test that 'all' filter allows all tools
    """
    state: AgentState = {
        "query": "find everything about the project",
        "user_id": 1,
        "filter": "all",
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    result_state = router_node(state)
    selected_tools = result_state["selected_tools"]
    
    # All tools are allowed
    all_tools = ["drive_search", "gmail_search", "calendar_fetch", "notion_search", "slack_search"]
    for tool in selected_tools:
        assert tool in all_tools, f"Tool {tool} is not a valid tool"


def test_no_filter_allows_all_tools():
    """
    Test that no filter (None) allows all tools
    """
    state: AgentState = {
        "query": "search for project information",
        "user_id": 1,
        "filter": None,
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    result_state = router_node(state)
    selected_tools = result_state["selected_tools"]
    
    # All tools are allowed
    all_tools = ["drive_search", "gmail_search", "calendar_fetch", "notion_search", "slack_search"]
    for tool in selected_tools:
        assert tool in all_tools, f"Tool {tool} is not a valid tool"
