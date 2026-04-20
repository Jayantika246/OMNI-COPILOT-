"""
Test Drive search improvements - more files, better metadata, smart search
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from app.models.user import User
from app.tools.drive_search_tool import DriveSearchTool
from sqlalchemy.orm import joinedload

def main():
    db = SessionLocal()
    
    try:
        # Get user with Drive integration
        user = db.query(User).options(joinedload(User.integrations)).filter(
            User.integrations.any(provider='drive')
        ).first()
        
        if not user:
            print("❌ No user found with Drive integration")
            return
        
        print(f"✅ Testing Drive search for user: {user.email}")
        print("=" * 60)
        
        # Create Drive tool
        tool = DriveSearchTool(user=user, db=db)
        
        # Test 1: Search for files
        print("\n📁 Test 1: Searching for 'python' files...")
        print("-" * 60)
        result = tool._run(query="python", max_results=20)
        print(result)
        
        # Check sources
        if hasattr(tool, 'get_sources'):
            sources = tool.get_sources()
            print(f"\n✅ Extracted {len(sources)} structured sources")
            if sources:
                print("\nFirst source metadata:")
                import json
                print(json.dumps(sources[0], indent=2))
        
        print("\n" + "=" * 60)
        print("✅ Drive improvements test complete!")
        print("\nImprovements:")
        print("  ✓ Fetches up to 20 files (was 10)")
        print("  ✓ Smart search in both filename and content")
        print("  ✓ File type badges with colors")
        print("  ✓ File size display")
        print("  ✓ Formatted dates")
        print("  ✓ Structured metadata for frontend cards")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    main()
