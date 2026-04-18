import os
from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import jwt, JWTError
from dotenv import load_dotenv
import httpx
from sqlalchemy.orm import Session
from app.models.user import User

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/api/auth/google/callback")
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"


class AuthService:
    @staticmethod
    def create_jwt(user_id: int) -> str:
        """Create JWT token for user"""
        expiration = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
        payload = {
            "user_id": user_id,
            "exp": expiration
        }
        return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

    @staticmethod
    def validate_jwt(token: str) -> int:
        """Validate JWT token and return user_id"""
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            user_id = payload.get("user_id")
            if user_id is None:
                raise ValueError("Invalid token payload")
            return user_id
        except JWTError:
            raise ValueError("Invalid or expired token")

    @staticmethod
    def initiate_oauth(provider: str) -> str:
        """Generate OAuth URL for provider"""
        if provider == "google":
            # Basic scopes for authentication
            scopes = [
                "openid",
                "email", 
                "profile"
            ]
            
            params = {
                "client_id": GOOGLE_CLIENT_ID,
                "redirect_uri": GOOGLE_REDIRECT_URI,
                "response_type": "code",
                "scope": " ".join(scopes),
                "access_type": "offline",
                "prompt": "consent"
            }
            
            from urllib.parse import urlencode
            query_string = urlencode(params)
            return f"{GOOGLE_AUTH_URL}?{query_string}"
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    @staticmethod
    async def handle_oauth_callback(provider: str, code: str, db: Session) -> Dict:
        """Handle OAuth callback and return user with JWT token"""
        if provider == "google":
            # Exchange code for tokens
            async with httpx.AsyncClient() as client:
                print(f"Exchanging code for token with redirect_uri: {GOOGLE_REDIRECT_URI}")
                token_response = await client.post(
                    GOOGLE_TOKEN_URL,
                    data={
                        "code": code,
                        "client_id": GOOGLE_CLIENT_ID,
                        "client_secret": GOOGLE_CLIENT_SECRET,
                        "redirect_uri": GOOGLE_REDIRECT_URI,
                        "grant_type": "authorization_code"
                    }
                )
                
                print(f"Token response status: {token_response.status_code}")
                print(f"Token response body: {token_response.text}")
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to exchange code for token: {token_response.text}")
                
                token_data = token_response.json()
                access_token = token_data.get("access_token")
                
                # Get user info
                userinfo_response = await client.get(
                    GOOGLE_USERINFO_URL,
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                
                if userinfo_response.status_code != 200:
                    raise ValueError("Failed to get user info")
                
                user_info = userinfo_response.json()
                email = user_info.get("email")
                name = user_info.get("name")
                
                # Check if user exists, create if not
                user = db.query(User).filter(User.email == email).first()
                if not user:
                    user = User(email=email, name=name)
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
        else:
            raise ValueError(f"Unsupported provider: {provider}")
