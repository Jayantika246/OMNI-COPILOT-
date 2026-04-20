"""GitHub tool for repository management and search."""
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from sqlalchemy.orm import Session
from datetime import datetime
import httpx
import logging

from ..models.user import User

logger = logging.getLogger(__name__)


class GitHubInput(BaseModel):
    """Input schema for GitHub operations."""
    query: str = Field(description="Query for GitHub. Format: 'list repos' or 'search <keyword>' or 'summarize <repo-name>'")


class GitHubTool(BaseTool):
    """Tool for GitHub repository operations."""
    
    name: str = "github"
    description: str = (
        "Access GitHub repositories. "
        "Query format: 'list repos' to list all repos, "
        "'search <keyword>' to search repos, "
        "'summarize <owner/repo>' to get repo details. "
        "Use this when user asks about GitHub repos, code, or projects."
    )
    args_schema: Type[BaseModel] = GitHubInput
    user: User
    db: Session
    
    class Config:
        arbitrary_types_allowed = True
    
    def __init__(self, **data):
        super().__init__(**data)
        self._repo_metadata = []
    
    def get_sources(self) -> list:
        """Return structured sources for frontend."""
        sources = []
        for repo in self._repo_metadata:
            sources.append({
                "tool": "github",
                "type": "repository",
                "title": repo['name'],
                "subtitle": repo['full_name'],
                "status": f"⭐ {repo['stars']} • {repo['language']}",
                "url": repo['url'],
                "metadata": {
                    "description": repo['description'],
                    "language": repo['language'],
                    "stars": repo['stars'],
                    "updated_at": repo['updated_at'],
                    "private": repo['private']
                }
            })
        return sources
    
    def _run(self, query: str) -> str:
        """Execute GitHub operation."""
        try:
            # Get user's GitHub integration
            github_integration = next(
                (i for i in self.user.integrations if i.provider == "github"),
                None
            )
            
            if not github_integration:
                return "GitHub is not connected. Please connect your GitHub account first."
            
            token = github_integration.access_token
            
            # Parse query to determine action
            query_lower = query.lower().strip()
            
            if query_lower.startswith("list"):
                return self._list_repos(token, 20)
            elif query_lower.startswith("search "):
                search_term = query[7:].strip()
                return self._search_repos(token, search_term, 20)
            elif query_lower.startswith("summarize "):
                repo_name = query[10:].strip()
                return self._summarize_repo(token, repo_name)
            else:
                # Default to listing repos
                return self._list_repos(token, 20)
                
        except Exception as e:
            logger.error(f"GitHub tool error: {str(e)}")
            return f"Error accessing GitHub: {str(e)}"
    
    def _list_repos(self, token: str, max_results: int) -> str:
        """List user's repositories."""
        try:
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self._async_list_repos(token, max_results))
            loop.close()
            return result
        except Exception as e:
            return f"Error listing repos: {str(e)}"
    
    async def _async_list_repos(self, token: str, max_results: int) -> str:
        """Async list repositories."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.github.com/user/repos",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"per_page": max_results, "sort": "updated"}
            )
            
            if response.status_code != 200:
                return f"Error: GitHub API returned {response.status_code}"
            
            repos = response.json()
            
            if not repos:
                return "No repositories found."
            
            # Store structured metadata for frontend
            self._repo_metadata = []
            
            result = f"Found {len(repos)} repositories:\n\n"
            for repo in repos:
                # Store metadata for frontend cards
                self._repo_metadata.append({
                    "name": repo['name'],
                    "full_name": repo['full_name'],
                    "description": repo.get('description', ''),
                    "language": repo.get('language', 'N/A'),
                    "stars": repo.get('stargazers_count', 0),
                    "url": repo['html_url'],
                    "updated_at": repo['updated_at'],
                    "private": repo.get('private', False)
                })
                
                result += f"**{repo['name']}** ({repo['full_name']})\n"
                if repo.get('description'):
                    result += f"  Description: {repo['description']}\n"
                if repo.get('language'):
                    result += f"  Language: {repo['language']}\n"
                result += f"  Stars: {repo.get('stargazers_count', 0)}\n"
                result += f"  Last updated: {repo['updated_at']}\n"
                result += f"  URL: {repo['html_url']}\n\n"
            
            return result
    
    def _search_repos(self, token: str, query: str, max_results: int) -> str:
        """Search repositories."""
        try:
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self._async_search_repos(token, query, max_results))
            loop.close()
            return result
        except Exception as e:
            return f"Error searching repos: {str(e)}"
    
    async def _async_search_repos(self, token: str, query: str, max_results: int) -> str:
        """Async search repositories."""
        async with httpx.AsyncClient() as client:
            # Search user's repos
            response = await client.get(
                "https://api.github.com/user/repos",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"per_page": 100}
            )
            
            if response.status_code != 200:
                return f"Error: GitHub API returned {response.status_code}"
            
            all_repos = response.json()
            query_lower = query.lower()
            
            # Filter repos by query
            matching_repos = [
                repo for repo in all_repos
                if query_lower in repo['name'].lower() or 
                   (repo.get('description') and query_lower in repo['description'].lower())
            ][:max_results]
            
            if not matching_repos:
                return f"No repositories found matching '{query}'."
            
            result = f"Found {len(matching_repos)} repositories matching '{query}':\n\n"
            for repo in matching_repos:
                result += f"**{repo['name']}**\n"
                if repo.get('description'):
                    result += f"  {repo['description']}\n"
                result += f"  Language: {repo.get('language', 'N/A')} | Stars: {repo.get('stargazers_count', 0)}\n"
                result += f"  URL: {repo['html_url']}\n\n"
            
            return result
    
    def _summarize_repo(self, token: str, repo_name: str) -> str:
        """Summarize a repository."""
        try:
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self._async_summarize_repo(token, repo_name))
            loop.close()
            return result
        except Exception as e:
            return f"Error summarizing repo: {str(e)}"
    
    async def _async_summarize_repo(self, token: str, repo_name: str) -> str:
        """Async summarize repository."""
        async with httpx.AsyncClient() as client:
            # Get README
            readme_response = await client.get(
                f"https://api.github.com/repos/{repo_name}/readme",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github.raw"
                }
            )
            readme = readme_response.text if readme_response.status_code == 200 else "No README found"
            
            # Get repo info
            repo_response = await client.get(
                f"https://api.github.com/repos/{repo_name}",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                }
            )
            
            if repo_response.status_code != 200:
                return f"Repository '{repo_name}' not found or not accessible."
            
            repo_info = repo_response.json()
            
            # Get open issues count
            issues_response = await client.get(
                f"https://api.github.com/repos/{repo_name}/issues",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"state": "open", "per_page": 5}
            )
            issues = issues_response.json() if issues_response.status_code == 200 else []
            
            # Get recent commits
            commits_response = await client.get(
                f"https://api.github.com/repos/{repo_name}/commits",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"per_page": 5}
            )
            commits = commits_response.json() if commits_response.status_code == 200 else []
            
            # Get contributors
            contributors_response = await client.get(
                f"https://api.github.com/repos/{repo_name}/contributors",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                params={"per_page": 5}
            )
            contributors = contributors_response.json() if contributors_response.status_code == 200 else []
            
            # Build summary
            result = f"# {repo_info['name']}\n\n"
            if repo_info.get('description'):
                result += f"{repo_info['description']}\n\n"
            
            result += f"**Stats:**\n"
            result += f"- Stars: {repo_info.get('stargazers_count', 0)}\n"
            result += f"- Forks: {repo_info.get('forks_count', 0)}\n"
            result += f"- Language: {repo_info.get('language', 'N/A')}\n"
            result += f"- Open Issues: {repo_info.get('open_issues_count', 0)}\n"
            result += f"- Last Updated: {repo_info.get('updated_at', 'N/A')}\n\n"
            
            # README summary (first 500 chars)
            result += f"**README Summary:**\n{readme[:500]}{'...' if len(readme) > 500 else ''}\n\n"
            
            # Recent issues
            if issues:
                result += f"**Recent Open Issues:**\n"
                for issue in issues[:5]:
                    result += f"- #{issue['number']}: {issue['title']}\n"
                result += "\n"
            
            # Recent commits
            if commits:
                result += f"**Recent Commits:**\n"
                for commit in commits[:5]:
                    msg = commit['commit']['message'].split('\n')[0]
                    author = commit['commit']['author']['name']
                    result += f"- {msg} (by {author})\n"
                result += "\n"
            
            # Top contributors
            if contributors:
                result += f"**Top Contributors:**\n"
                for contrib in contributors[:5]:
                    result += f"- {contrib['login']} ({contrib['contributions']} contributions)\n"
            
            return result
    
    async def _arun(self, query: str) -> str:
        """Async version - not implemented."""
        return self._run(query)
