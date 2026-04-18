"""Test database initialization"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app.database import init_db, engine
    from app.models.base import Base
    
    print("Initializing database...")
    init_db()
    
    # Check that all tables were created
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    expected_tables = ['users', 'integrations', 'conversations', 'messages']
    
    print(f"\nCreated tables: {tables}")
    
    for table in expected_tables:
        if table in tables:
            print(f"✓ Table '{table}' created successfully")
        else:
            print(f"✗ Table '{table}' missing")
            sys.exit(1)
    
    print("\n✅ Database initialization successful!")
    
    # Close engine connection before cleanup
    engine.dispose()
    
    # Clean up test database
    if os.path.exists("omni_copilot.db"):
        try:
            os.remove("omni_copilot.db")
            print("✓ Test database cleaned up")
        except PermissionError:
            print("⚠ Test database file locked (this is OK)")
    
except Exception as e:
    print(f"\n❌ Database initialization failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
