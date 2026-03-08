#!/usr/bin/env python3
import time
import httpx
from datetime import datetime
from typing import Any
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("http-client")

request_history: list[dict] = []
environments: dict[str, dict] = {}
saved_requests: dict[str, dict] = {}

def _make_request(method: str, url: str, headers: dict = None, body: Any = None,
                  auth_type: str = None, auth_value: str = None, timeout: int = 30) -> dict:
    headers = headers or {}
    if auth_type == "bearer" and auth_value:
        headers["Authorization"] = f"Bearer {auth_value}"
    elif auth_type == "basic" and auth_value:
        headers["Authorization"] = f"Basic {auth_value}"
    elif auth_type == "api_key" and auth_value:
        headers["X-API-Key"] = auth_value

    start = time.time()
    try:
        with httpx.Client(timeout=timeout, verify=False) as client:
            response = client.request(method, url, headers=headers, json=body if body else None)
        elapsed = round((time.time() - start) * 1000, 2)
        try:
            resp_body = response.json()
        except:
            resp_body = response.text

        request_history.append({
            "timestamp": datetime.now().isoformat(), "method": method,
            "url": url, "status": response.status_code, "time_ms": elapsed
        })
        return {"status_code": response.status_code, "headers": dict(response.headers),
                "body": resp_body, "time_ms": elapsed, "size_bytes": len(response.content)}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def http_request(url: str, method: str = "GET", headers: dict = None, body: dict = None,
                 auth_type: str = None, auth_value: str = None, timeout: int = 30) -> dict:
    """Make HTTP request (GET/POST/PUT/DELETE/PATCH)"""
    return _make_request(method, url, headers, body, auth_type, auth_value, timeout)

@mcp.tool()
def get_history(limit: int = 10) -> list:
    """Get recent request history"""
    return request_history[-limit:]

@mcp.tool()
def set_environment(name: str, base_url: str, headers: dict = None) -> dict:
    """Set environment config (base_url, default headers)"""
    environments[name] = {"base_url": base_url, "headers": headers or {}}
    return {"success": True, "env": name}

@mcp.tool()
def list_environments() -> dict:
    """List all environments"""
    return environments

@mcp.tool()
def save_request(name: str, method: str, url: str, headers: dict = None, body: dict = None) -> dict:
    """Save a request for reuse"""
    saved_requests[name] = {"method": method, "url": url, "headers": headers, "body": body}
    return {"saved": name}

@mcp.tool()
def run_saved(name: str) -> dict:
    """Run a saved request"""
    req = saved_requests.get(name)
    if not req:
        return {"error": f"Request '{name}' not found"}
    return _make_request(req["method"], req["url"], req.get("headers"), req.get("body"))

@mcp.tool()
def list_saved() -> list:
    """List saved requests"""
    return list(saved_requests.keys())

if __name__ == "__main__":
    mcp.run(transport="stdio")
