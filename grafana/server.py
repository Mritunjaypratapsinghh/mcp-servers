#!/usr/bin/env python3
import os
import httpx
from typing import Optional
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("grafana")


class GrafanaClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip("/")
        self.headers = {"Authorization": f"Bearer {api_key}"}

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        url = f"{self.base_url}/api{endpoint}"
        with httpx.Client(verify=False) as client:
            response = client.request(method, url, headers=self.headers, **kwargs)
            response.raise_for_status()
            return response.json() if response.content else {}


grafana_client: Optional[GrafanaClient] = None

_url = os.environ.get("GRAFANA_URL")
_key = os.environ.get("GRAFANA_API_KEY")
if _url and _key:
    grafana_client = GrafanaClient(_url, _key)


def _get_client() -> GrafanaClient:
    if not grafana_client:
        raise RuntimeError("Not connected. Use connect_grafana or set GRAFANA_URL and GRAFANA_API_KEY env vars.")
    return grafana_client


@mcp.tool()
def connect_grafana(base_url: str, api_key: str) -> dict:
    """Connect to Grafana instance"""
    global grafana_client
    grafana_client = GrafanaClient(base_url, api_key)
    return {"status": "connected", "base_url": base_url}


@mcp.tool()
def list_dashboards() -> dict:
    """List all dashboards"""
    return _get_client()._request("GET", "/search?type=dash-db")


@mcp.tool()
def get_dashboard(uid: str) -> dict:
    """Get dashboard by UID"""
    return _get_client()._request("GET", f"/dashboards/uid/{uid}")


@mcp.tool()
def list_datasources() -> dict:
    """List all data sources"""
    return _get_client()._request("GET", "/datasources")


@mcp.tool()
def get_alerts() -> dict:
    """Get alert rules"""
    return _get_client()._request("GET", "/ruler/grafana/api/v1/rules")


@mcp.tool()
def query_datasource(datasource_uid: str, query: str, from_time: str = "now-1h", to_time: str = "now") -> dict:
    """Query a data source"""
    payload = {
        "queries": [{"datasource": {"uid": datasource_uid}, "expr": query, "refId": "A"}],
        "from": from_time,
        "to": to_time,
    }
    return _get_client()._request("POST", "/ds/query", json=payload)


@mcp.tool()
def get_folders() -> dict:
    """List all folders"""
    return _get_client()._request("GET", "/folders")


if __name__ == "__main__":
    mcp.run()
