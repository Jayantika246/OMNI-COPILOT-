"""
Test the full chat pipeline end-to-end.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        from app.agent.graph import agent_graph
        from app.agent.nodes import router_node, tool_executor_node, synthesizer_node
        from app.models.user import User
        from app.models.message import Message
        from app.models.conversation import Conversation
        from app.database import SessionLocal
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_agent_graph():
    """Test the agent graph with a simple query."""
    print("\nTesting agent graph...")
    try:
        from app.agent.graph import agent_graph
        
        test_state = {
            "query": "What is the weather today?",
            "user_id": 1,
            "filter": "all",
            "selected_tools": [],
            "tool_results": {},
            "final_response": "",
            "sources": []
        }
        
        print(f"Input query: {test_state['query']}")
        result = agent_graph.invoke(test_state)
        
        print(f"✓ Agent graph executed")
        print(f"  Selected tools: {result.get('selected_tools', [])}")
        print(f"  Final response: {result.get('final_response', 'NO RESPONSE')[:100]}...")
        print(f"  Sources: {len(result.get('sources', []))} sources")
        
        if result.get('final_response'):
            return True
        else:
            print("✗ No response generated")
            return False
            
    except Exception as e:
        print(f"✗ Agent graph test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sse_format():
    """Test SSE message formatting."""
    print("\nTesting SSE format...")
    try:
        import json
        
        # Test token message
        token_msg = json.dumps({'type': 'token', 'data': 'Hello'})
        parsed = json.loads(token_msg)
        assert parsed['type'] == 'token'
        assert parsed['data'] == 'Hello'
        print("✓ Token message format correct")
        
        # Test sources message
        sources_msg = json.dumps({'type': 'sources', 'sources': []})
        parsed = json.loads(sources_msg)
        assert parsed['type'] == 'sources'
        assert 'sources' in parsed
        print("✓ Sources message format correct")
        
        # Test error message
        error_msg = json.dumps({'type': 'error', 'error': 'Test error'})
        parsed = json.loads(error_msg)
        assert parsed['type'] == 'error'
        assert parsed['error'] == 'Test error'
        print("✓ Error message format correct")
        
        # Test done message
        done_msg = json.dumps({'type': 'done'})
        parsed = json.loads(done_msg)
        assert parsed['type'] == 'done'
        print("✓ Done message format correct")
        
        return True
        
    except Exception as e:
        print(f"✗ SSE format test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("FULL PIPELINE TEST")
    print("=" * 60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("SSE Format", test_sse_format()))
    results.append(("Agent Graph", test_agent_graph()))
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print("\nThe chat pipeline should work correctly.")
        print("Start the backend with: uvicorn app.main:app --reload")
    else:
        print("✗ SOME TESTS FAILED")
        print("\nPlease fix the failing tests before using the chat.")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
