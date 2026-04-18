"""
Property-based tests for agent orchestration.

Tests Properties:
- Property 10: Router receives all messages
- Property 11: Router produces tool selections
- Property 12: Parallel tool execution
- Property 13: Synthesizer generates responses

Validates: Requirements 3.2, 3.3, 3.4, 3.5
"""
import pytest
import asyncio
from hypothesis import given, strategies as st, settings
from app.agent.state import AgentState
from app.agent.nodes import router_node, tool_executor_node, synthesizer_node


# Property 10: Router receives all messages
@given(
    query=st.text(min_size=1, max_size=200),
    user_id=st.integers(min_value=1, max_value=10000)
)
@settings(max_examples=10, deadline=None)
def test_router_receives_all_messages(query, user_id):
    """
    Feature: omni-copilot, Property 10: Router receives all messages
    
    For any chat message received by the backend, the Agent should pass it to the Router Node.
    Validates: Requirements 3.2
    """
    # Create initial state with a message
    state: AgentState = {
        "query": query,
        "user_id": user_id,
        "filter": None,
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    # Pass to router node
    result_state = router_node(state)
    
    # Verify the router received and processed the message
    assert "query" in result_state
    assert result_state["query"] == query
    assert result_state["user_id"] == user_id


# Property 11: Router produces tool selections
@given(
    query=st.text(min_size=1, max_size=200),
    user_id=st.integers(min_value=1, max_value=10000),
    filter_pref=st.one_of(st.none(), st.sampled_from(["all", "docs", "mail", "calendar"]))
)
@settings(max_examples=10, deadline=None)
def test_router_produces_tool_selections(query, user_id, filter_pref):
    """
    Feature: omni-copilot, Property 11: Router produces tool selections
    
    For any query processed by the Router Node, the Agent should produce a list of selected tools
    based on available integrations.
    Validates: Requirements 3.3
    """
    # Create initial state
    state: AgentState = {
        "query": query,
        "user_id": user_id,
        "filter": filter_pref,
        "selected_tools": [],
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    # Pass to router node
    result_state = router_node(state)
    
    # Verify tool selection was produced
    assert "selected_tools" in result_state
    assert isinstance(result_state["selected_tools"], list)
    assert len(result_state["selected_tools"]) > 0
    
    # Verify all selected tools are valid
    valid_tools = ["drive_search", "gmail_search", "calendar_fetch", "notion_search", "slack_search"]
    for tool in result_state["selected_tools"]:
        assert tool in valid_tools
    
    # Verify filter is respected if provided
    if filter_pref == "docs":
        for tool in result_state["selected_tools"]:
            assert tool in ["drive_search", "notion_search"]
    elif filter_pref == "mail":
        for tool in result_state["selected_tools"]:
            assert tool in ["gmail_search"]
    elif filter_pref == "calendar":
        for tool in result_state["selected_tools"]:
            assert tool in ["calendar_fetch"]


# Property 12: Parallel tool execution
@given(
    query=st.text(min_size=1, max_size=200),
    user_id=st.integers(min_value=1, max_value=10000),
    selected_tools=st.lists(
        st.sampled_from(["drive_search", "gmail_search", "calendar_fetch", "notion_search", "slack_search"]),
        min_size=1,
        max_size=5,
        unique=True
    )
)
@settings(max_examples=10, deadline=None)
def test_parallel_tool_execution(query, user_id, selected_tools):
    """
    Feature: omni-copilot, Property 12: Parallel tool execution
    
    For any set of selected tools, the Tool Executor Node should execute them concurrently using asyncio.
    Validates: Requirements 3.4
    """
    # Create state with selected tools
    state: AgentState = {
        "query": query,
        "user_id": user_id,
        "filter": None,
        "selected_tools": selected_tools,
        "tool_results": {},
        "final_response": "",
        "sources": []
    }
    
    # Execute tools synchronously (hypothesis doesn't support async directly)
    result_state = asyncio.run(tool_executor_node(state))
    
    # Verify all tools were executed
    assert "tool_results" in result_state
    assert len(result_state["tool_results"]) == len(selected_tools)
    
    # Verify each selected tool has results
    for tool in selected_tools:
        assert tool in result_state["tool_results"]
    
    # Verify sources were collected
    assert "sources" in result_state
    assert isinstance(result_state["sources"], list)


# Property 13: Synthesizer generates responses
@given(
    query=st.text(min_size=1, max_size=200),
    user_id=st.integers(min_value=1, max_value=10000)
)
@settings(max_examples=10, deadline=None)
def test_synthesizer_generates_responses(query, user_id):
    """
    Feature: omni-copilot, Property 13: Synthesizer generates responses
    
    For any completed tool execution results, the Synthesizer Node should generate a response
    using Llama 3 via Groq.
    Validates: Requirements 3.5
    """
    # Create state with tool results
    state: AgentState = {
        "query": query,
        "user_id": user_id,
        "filter": None,
        "selected_tools": ["drive_search"],
        "tool_results": {
            "drive_search": {
                "tool": "drive_search",
                "results": "Mock results from drive_search",
                "status": "success"
            }
        },
        "final_response": "",
        "sources": []
    }
    
    # Pass to synthesizer node
    result_state = synthesizer_node(state)
    
    # Verify response was generated
    assert "final_response" in result_state
    assert isinstance(result_state["final_response"], str)
    assert len(result_state["final_response"]) > 0
