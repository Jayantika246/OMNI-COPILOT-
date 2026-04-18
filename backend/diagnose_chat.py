"""
Diagnostic script to test chat functionality without running the full server.
"""
import os
import sys

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

def check_environment():
    """Check if all required environment variables are set."""
    print("=" * 60)
    print("ENVIRONMENT CHECK")
    print("=" * 60)
    
    required_vars = [
        "DATABASE_URL",
        "JWT_SECRET",
        "GROQ_API_KEY",
        "GOOGLE_CLIENT_ID",
        "GOOGLE_CLIENT_SECRET"
    ]
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if "SECRET" in var or "KEY" in var:
                display_value = value[:10] + "..." if len(value) > 10 else "***"
            else:
                display_value = value[:50] + "..." if len(value) > 50 else value
            print(f"✓ {var}: {display_value}")
        else:
            print(f"✗ {var}: NOT SET")
    
    print()

def test_agent_graph():
    """Test the agent graph with a simple query."""
    print("=" * 60)
    print("AGENT GRAPH TEST")
    print("=" * 60)
    
    try:
        from app.agent.graph import agent_graph
        print("✓ Agent graph imported successfully")
        
        # Create a test state
        test_state = {
            "query": "Hello, this is a test",
            "user_id": 1,
            "filter": "all",
            "selected_tools": [],
            "tool_results": {},
            "final_response": "",
            "sources": []
        }
        
        print("\nRunning agent graph with test query...")
        print(f"Query: {test_state['query']}")
        
        result = agent_graph.invoke(test_state)
        
        print("\n✓ Agent graph executed successfully")
        print(f"\nFinal response: {result.get('final_response', 'NO RESPONSE')}")
        print(f"Selected tools: {result.get('selected_tools', [])}")
        print(f"Number of sources: {len(result.get('sources', []))}")
        
    except Exception as e:
        print(f"\n✗ Agent graph test failed: {e}")
        import traceback
        print(traceback.format_exc())
    
    print()

def test_database():
    """Test database connection."""
    print("=" * 60)
    print("DATABASE TEST")
    print("=" * 60)
    
    try:
        from app.database import SessionLocal, engine
        from app.models.user import User
        
        print("✓ Database modules imported successfully")
        
        # Try to create a session
        db = SessionLocal()
        print("✓ Database session created")
        
        # Try a simple query
        user_count = db.query(User).count()
        print(f"✓ Database query successful: {user_count} users in database")
        
        db.close()
        
    except Exception as e:
        print(f"\n✗ Database test failed: {e}")
        import traceback
        print(traceback.format_exc())
    
    print()

def main():
    """Run all diagnostic tests."""
    print("\n" + "=" * 60)
    print("OMNI COPILOT CHAT DIAGNOSTICS")
    print("=" * 60 + "\n")
    
    check_environment()
    test_database()
    test_agent_graph()
    
    print("=" * 60)
    print("DIAGNOSTICS COMPLETE")
    print("=" * 60)
    print("\nIf all tests passed, the backend should work correctly.")
    print("If any tests failed, check the error messages above.")
    print("\nTo start the backend server, run:")
    print("  cd backend")
    print("  uvicorn app.main:app --reload")

if __name__ == "__main__":
    main()
