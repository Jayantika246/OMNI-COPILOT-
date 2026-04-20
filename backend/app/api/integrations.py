from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import List
import os
from app.database import get_db
from app.services.integration_service import IntegrationService
from app.api.dependencies import get_current_user
from app.models.user import User
from pydantic import BaseModel

router = APIRouter(prefix="/api/integrations", tags=["integrations"])


class IntegrationResponse(BaseModel):
    id: int
    provider: str
    connected: bool
    scope: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[IntegrationResponse])
async def get_integrations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all integrations for the authenticated user"""
    try:
        integrations = IntegrationService.get_user_integrations(db, current_user.id)
        return [
            IntegrationResponse(
                id=integration.id,
                provider=integration.provider,
                connected=True,
                scope=integration.scope
            )
            for integration in integrations
        ]
    except Exception as e:
        print(f"[INTEGRATIONS] Error fetching integrations:", str(e))
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/connect/{provider}")
async def connect_integration(
    provider: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Initiate OAuth flow for a provider"""
    try:
        print(f"[INTEGRATIONS] Connecting {provider} for user {current_user.id}")
        oauth_url = IntegrationService.initiate_integration_oauth(
            provider=provider,
            user_id=current_user.id
        )
        print(f"[INTEGRATIONS] Generated OAuth URL: {oauth_url}")
        return {"url": oauth_url}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"[INTEGRATIONS] Error connecting {provider}:", str(e))
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/disconnect/{provider}")
async def disconnect_integration(
    provider: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Disconnect an integration for the authenticated user"""
    try:
        # Find the integration for this user and provider
        from app.models.integration import Integration
        integration = db.query(Integration).filter(
            Integration.user_id == current_user.id,
            Integration.provider == provider
        ).first()
        
        if not integration:
            raise HTTPException(status_code=404, detail=f"{provider} integration not found")
        
        # Delete the integration
        IntegrationService.revoke_integration(db, integration.id)
        
        return {"success": True, "message": f"{provider} disconnected successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"[INTEGRATIONS] Error disconnecting {provider}:", str(e))
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/callback/{provider}")
async def integration_callback(
    provider: str,
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db)
):
    """Handle OAuth callback for a provider"""
    try:
        # Map callback provider to internal provider name
        internal_provider = "drive" if provider == "google_drive" else provider
        print(f"[OAUTH] Callback received for {provider}, mapped to {internal_provider}")
        
        result = await IntegrationService.handle_integration_callback(
            provider=internal_provider,
            code=code,
            state=state,
            db=db
        )
        # Redirect to frontend onboarding page with success
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        return RedirectResponse(url=f"{frontend_url}/onboarding?success=true&provider={provider}")
    except ValueError as e:
        print(f"[OAUTH] ValueError in callback: {str(e)}")
        # Redirect to frontend with error
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        return RedirectResponse(url=f"{frontend_url}/onboarding?error={str(e)}")
    except Exception as e:
        print(f"[OAUTH] Exception in callback: {str(e)}")
        import traceback
        traceback.print_exc()
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        return RedirectResponse(url=f"{frontend_url}/onboarding?error=unknown")
