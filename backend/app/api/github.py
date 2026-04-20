from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
import httpx
from app.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.models.integration import Integration
from pydantic import BaseModel

router = APIRouter(prefix="/api/integrations/github", tags=["github"])


class CreateIssueRequest(BaseModel):
    repo: str
    title: str
    body: str


class CreatePRRequest(BaseModel):
    repo: str
    title: str
    body: str
    head: str
    base: str


async def get_github_token(db: Session, user_id: int) -> str:
    """Get GitHub access token for user"""
    integration = db.query(Integration).filter(
        Integration.user_id == user_id,
        Integration.provider == "github"
    ).first()
    
    if not integration:
        raise HTTPException(status_code=404, detail="GitHub not connected")
    
    return integration.access_token


@router.get("/repos")
async def list_repos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's GitHub repositories"""
    try:
        token = await get_github_token(db, current_user.id)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.github.com/user/repos",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"per_page": 100, "sort": "updated"}
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail=response.text)
            
            repos = response.json()
            return [
                {
                    "name": repo["name"],
                    "full_name": repo["full_name"],
                    "description": repo.get("description"),
                    "url": repo["html_url"],
                    "private": repo["private"],
                    "updated_at": repo["updated_at"]
                }
                for repo in repos
            ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/issues")
async def create_issue(
    request: CreateIssueRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a GitHub issue"""
    try:
        token = await get_github_token(db, current_user.id)
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://api.github.com/repos/{request.repo}/issues",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                json={
                    "title": request.title,
                    "body": request.body
                }
            )
            
            if response.status_code not in [200, 201]:
                raise HTTPException(status_code=response.status_code, detail=response.text)
            
            issue = response.json()
            return {
                "number": issue["number"],
                "title": issue["title"],
                "url": issue["html_url"],
                "state": issue["state"]
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pulls")
async def create_pull_request(
    request: CreatePRRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a GitHub pull request"""
    try:
        token = await get_github_token(db, current_user.id)
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://api.github.com/repos/{request.repo}/pulls",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                json={
                    "title": request.title,
                    "body": request.body,
                    "head": request.head,
                    "base": request.base
                }
            )
            
            if response.status_code not in [200, 201]:
                raise HTTPException(status_code=response.status_code, detail=response.text)
            
            pr = response.json()
            return {
                "number": pr["number"],
                "title": pr["title"],
                "url": pr["html_url"],
                "state": pr["state"]
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summarize")
async def summarize_repo(
    repo: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Summarize a GitHub repository (README + open issues + recent commits)"""
    try:
        token = await get_github_token(db, current_user.id)
        
        async with httpx.AsyncClient() as client:
            # Get README
            readme_response = await client.get(
                f"https://api.github.com/repos/{repo}/readme",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github.raw"
                }
            )
            readme = readme_response.text if readme_response.status_code == 200 else "No README found"
            
            # Get open issues
            issues_response = await client.get(
                f"https://api.github.com/repos/{repo}/issues",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"state": "open", "per_page": 10}
            )
            issues = issues_response.json() if issues_response.status_code == 200 else []
            
            # Get recent commits
            commits_response = await client.get(
                f"https://api.github.com/repos/{repo}/commits",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"per_page": 10}
            )
            commits = commits_response.json() if commits_response.status_code == 200 else []
            
            return {
                "repo": repo,
                "readme": readme[:1000] + "..." if len(readme) > 1000 else readme,
                "open_issues": [
                    {
                        "number": issue["number"],
                        "title": issue["title"],
                        "url": issue["html_url"]
                    }
                    for issue in issues
                ],
                "recent_commits": [
                    {
                        "sha": commit["sha"][:7],
                        "message": commit["commit"]["message"].split("\n")[0],
                        "author": commit["commit"]["author"]["name"],
                        "date": commit["commit"]["author"]["date"]
                    }
                    for commit in commits
                ]
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
