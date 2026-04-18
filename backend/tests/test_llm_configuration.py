"""
Property-based tests for LLM configuration.

Tests Properties:
- Property 71: ChatGroq usage
- Property 72: Llama 3 model specification
- Property 73: Streaming mode enabled

Validates: Requirements 18.1, 18.2, 18.3
"""
import pytest
from hypothesis import given, strategies as st, settings
from app.agent.nodes import llm
from langchain_groq import ChatGroq


# Property 71: ChatGroq usage
def test_chatgroq_usage():
    """
    Feature: omni-copilot, Property 71: ChatGroq usage
    
    For all response generation by the Synthesizer Node, the Agent should use the ChatGroq class
    from langchain_groq.
    Validates: Requirements 18.1
    """
    # Verify the LLM is an instance of ChatGroq
    assert isinstance(llm, ChatGroq), f"Expected ChatGroq instance, got {type(llm)}"


# Property 72: Llama 3 model specification
def test_llama3_model_specification():
    """
    Feature: omni-copilot, Property 72: Llama 3 model specification
    
    For all ChatGroq calls, the Agent should specify a Llama 3 model.
    Validates: Requirements 18.2
    
    Note: The design doc specifies llama3-70b-8192, but this model has been decommissioned.
    We're using llama-3.3-70b-versatile which is the current recommended Llama 3 model.
    """
    # Verify the model is a Llama 3 variant
    assert hasattr(llm, "model_name"), "LLM should have model_name attribute"
    model_name = llm.model_name.lower()
    
    # Check that it's a Llama 3 model
    assert "llama" in model_name, f"Expected Llama model, got {llm.model_name}"
    assert "3" in model_name, f"Expected Llama 3 model, got {llm.model_name}"


# Property 73: Streaming mode enabled
def test_streaming_mode_enabled():
    """
    Feature: omni-copilot, Property 73: Streaming mode enabled
    
    For all ChatGroq calls, the Agent should enable streaming mode.
    Validates: Requirements 18.3
    """
    # Verify streaming is enabled
    assert hasattr(llm, "streaming"), "LLM should have streaming attribute"
    assert llm.streaming is True, f"Expected streaming=True, got streaming={llm.streaming}"
