"""Quick test to verify all modules can be imported"""
import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Testing imports...")
    
    # Test models
    from app.models.base import Base
    from app.models.user import User
    from app.models.integration import Integration
    from app.models.conversation import Conversation
    from app.models.message import Message
    print("✓ Models imported successfully")
    
    # Test schemas
    from app.schemas.user import UserCreate, UserResponse
    from app.schemas.integration import IntegrationResponse
    from app.schemas.message import MessageCreate, MessageResponse
    print("✓ Schemas imported successfully")
    
    # Test services
    from app.services.auth_service import AuthService
    from app.services.integration_service import IntegrationService
    from app.services.chat_service import ChatService
    print("✓ Services imported successfully")
    
    # Test database
    from app.database import get_db, init_db
    print("✓ Database module imported successfully")
    
    print("\n✅ All imports successful! Backend structure is valid.")
    
except Exception as e:
    print(f"\n❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
