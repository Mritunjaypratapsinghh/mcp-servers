#!/usr/bin/env python3
import os
import httpx
from typing import Optional
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("gitlab")


class GitLabClient:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip("/")
        self.headers = {"Authorization": f"Bearer {token}"}

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        url = f"{self.base_url}/api/v4{endpoint}"
        with httpx.Client(verify=False) as client:
            response = client.request(method, url, headers=self.headers, **kwargs)
            response.raise_for_status()
            return response.json() if response.content else {}


gitlab_client: Optional[GitLabClient] = None

# Auto-connect if env vars are set
_url = os.environ.get("GITLAB_URL")
_token = os.environ.get("GITLAB_TOKEN")
if _url and _token:
    gitlab_client = GitLabClient(_url, _token)


def _get_client() -> GitLabClient:
    if not gitlab_client:
        raise RuntimeError("Not connected. Use connect_gitlab or set GITLAB_URL and GITLAB_TOKEN env vars.")
    return gitlab_client


@mcp.tool()
def connect_gitlab(base_url: str, token: str) -> dict:
    """Connect to GitLab instance"""
    global gitlab_client
    gitlab_client = GitLabClient(base_url, token)
    return {"status": "connected", "base_url": base_url}


@mcp.tool()
def list_projects(per_page: int = 20) -> dict:
    """List GitLab projects"""
    return _get_client()._request("GET", "/projects", params={"per_page": per_page})


@mcp.tool()
def get_project(project_id: str) -> dict:
    """Get project details"""
    return _get_client()._request("GET", f"/projects/{project_id}")


@mcp.tool()
def list_issues(project_id: str, state: str = "opened") -> dict:
    """List project issues"""
    return _get_client()._request("GET", f"/projects/{project_id}/issues", params={"state": state})


@mcp.tool()
def create_issue(project_id: str, title: str, description: str = "") -> dict:
    """Create new issue"""
    return _get_client()._request("POST", f"/projects/{project_id}/issues", json={"title": title, "description": description})


@mcp.tool()
def list_merge_requests(project_id: str, state: str = "opened") -> dict:
    """List merge requests"""
    return _get_client()._request("GET", f"/projects/{project_id}/merge_requests", params={"state": state})


@mcp.tool()
def get_pipelines(project_id: str) -> dict:
    """Get project pipelines"""
    return _get_client()._request("GET", f"/projects/{project_id}/pipelines")


@mcp.tool()
def create_merge_request(project_id: str, source_branch: str, target_branch: str, title: str, description: str = "") -> dict:
    """Create new merge request"""
    return _get_client()._request("POST", f"/projects/{project_id}/merge_requests",
                                  json={"source_branch": source_branch, "target_branch": target_branch,
                                        "title": title, "description": description})


if __name__ == "__main__":
    mcp.run()
