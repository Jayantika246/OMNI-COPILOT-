from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.auth_service import AuthService
from app.models.user import User
from pydantic import BaseModel
import os

router = APIRouter(prefix="/auth", tags=["auth"])


class AuthResponse(BaseModel):
    token: str
    user: dict


@router.post("/google")
async def initiate_google_oauth():
    """Initiate Google OAuth flow"""
    try:
        oauth_url = AuthService.initiate_oauth("google")
        return {"url": oauth_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/dev-login")
async def dev_login(db: Session = Depends(get_db)):
    """Development login bypass - creates/returns a test user"""
    try:
        # Check if test user exists
        test_email = "test@omni-copilot.dev"
        user = db.query(User).filter(User.email == test_email).first()
        
        if not user:
            # Create test user
            user = User(email=test_email, name="Test User")
            db.add(user)
            db.commit()
            db.refresh(user)
        
        # Create JWT token
        jwt_token = AuthService.create_jwt(user.id)
        
        return {
            "token": jwt_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/google/callback")
async def google_oauth_callback(
    code: str = Query(...),
    db: Session = Depends(get_db)
):
    """Handle Google OAuth callback"""
    try:
        print(f"[AUTH] Received OAuth callback with code: {code[:20]}...")
        result = await AuthService.handle_oauth_callback("google", code, db)
        print(f"[AUTH] OAuth successful for user: {result['user']['email']}")
        
        # Redirect to frontend with token
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        token = result["token"]
        user_id = result["user"]["id"]
        user_email = result["user"]["email"]
        user_name = result["user"]["name"]
        
        # Redirect to onboarding page with token and user info in URL
        from urllib.parse import quote
        redirect_url = f"{frontend_url}/onboarding?token={token}&id={user_id}&email={quote(user_email)}&name={quote(user_name)}"
        print(f"[AUTH] Redirecting to: {redirect_url}")
        
        return RedirectResponse(url=redirect_url)
        
    except ValueError as e:
        print(f"[AUTH ERROR] ValueError in OAuth callback: {str(e)}")
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        return RedirectResponse(url=f"{frontend_url}/login?error={str(e)}")
    except Exception as e:
        print(f"[AUTH ERROR] Exception in OAuth callback: {str(e)}")
        import traceback
        print(traceback.format_exc())
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        return RedirectResponse(url=f"{frontend_url}/login?error=authentication_failed")
