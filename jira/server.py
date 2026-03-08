#!/usr/bin/env python3
"""JIRA MCP Server"""
import asyncio
import os
from typing import Any, Dict, List
import requests
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio

JIRA_URL = os.environ.get("JIRA_URL")
JIRA_USERNAME = os.environ.get("JIRA_USERNAME")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN")

server = Server("jira")


def _auth():
    return (JIRA_USERNAME, JIRA_API_TOKEN)


@server.list_tools()
async def list_tools() -> List[Tool]:
    return [
        Tool(name="search_issues", description="Search for JIRA issues using JQL",
             inputSchema={"type": "object", "properties": {"jql": {"type": "string"}, "max_results": {"type": "integer", "default": 10}}, "required": ["jql"]}),
        Tool(name="get_issue", description="Get details of a specific JIRA issue",
             inputSchema={"type": "object", "properties": {"issue_key": {"type": "string"}}, "required": ["issue_key"]}),
        Tool(name="create_issue", description="Create a new JIRA issue",
             inputSchema={"type": "object", "properties": {"project_key": {"type": "string"}, "issue_type": {"type": "string"}, "summary": {"type": "string"}, "description": {"type": "string"}}, "required": ["project_key", "issue_type", "summary"]}),
        Tool(name="update_issue", description="Update a JIRA issue",
             inputSchema={"type": "object", "properties": {"issue_key": {"type": "string"}, "summary": {"type": "string"}, "description": {"type": "string"}, "assignee": {"type": "string"}, "priority": {"type": "string"}}, "required": ["issue_key"]}),
        Tool(name="add_comment", description="Add a comment to a JIRA issue",
             inputSchema={"type": "object", "properties": {"issue_key": {"type": "string"}, "comment": {"type": "string"}}, "required": ["issue_key", "comment"]}),
        Tool(name="transition_issue", description="Transition a JIRA issue to a new status",
             inputSchema={"type": "object", "properties": {"issue_key": {"type": "string"}, "transition": {"type": "string"}}, "required": ["issue_key", "transition"]}),
        Tool(name="assign_issue", description="Assign a JIRA issue to a user",
             inputSchema={"type": "object", "properties": {"issue_key": {"type": "string"}, "assignee": {"type": "string"}}, "required": ["issue_key", "assignee"]}),
        Tool(name="get_transitions", description="Get available transitions for a JIRA issue",
             inputSchema={"type": "object", "properties": {"issue_key": {"type": "string"}}, "required": ["issue_key"]}),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    if not all([JIRA_URL, JIRA_USERNAME, JIRA_API_TOKEN]):
        return [TextContent(type="text", text="Set JIRA_URL, JIRA_USERNAME, and JIRA_API_TOKEN environment variables.")]
    try:
        handlers = {
            "search_issues": lambda: search_issues(arguments.get("jql", ""), arguments.get("max_results", 10)),
            "get_issue": lambda: get_issue(arguments["issue_key"]),
            "create_issue": lambda: create_issue(arguments),
            "update_issue": lambda: update_issue(arguments),
            "add_comment": lambda: add_comment(arguments["issue_key"], arguments["comment"]),
            "transition_issue": lambda: transition_issue(arguments["issue_key"], arguments["transition"]),
            "assign_issue": lambda: assign_issue(arguments["issue_key"], arguments["assignee"]),
            "get_transitions": lambda: get_transitions(arguments["issue_key"]),
        }
        return await handlers[name]()
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {e}")]


async def search_issues(jql: str, max_results: int) -> List[TextContent]:
    resp = requests.get(f"{JIRA_URL}/rest/api/3/search/jql", auth=_auth(),
                        params={"jql": jql, "maxResults": max_results, "fields": "key,summary,status,assignee"})
    resp.raise_for_status()
    issues = resp.json().get("issues", [])
    if not issues:
        return [TextContent(type="text", text="No issues found.")]
    result = f"Found {len(issues)} issues:\n\n"
    for i in issues:
        f = i["fields"]
        assignee = f["assignee"]["displayName"] if f["assignee"] else "Unassigned"
        result += f"• {i['key']}: {f['summary']}\n  Status: {f['status']['name']} | Assignee: {assignee}\n\n"
    return [TextContent(type="text", text=result)]


async def get_issue(issue_key: str) -> List[TextContent]:
    resp = requests.get(f"{JIRA_URL}/rest/api/3/issue/{issue_key}", auth=_auth())
    resp.raise_for_status()
    f = resp.json()["fields"]
    result = f"Issue: {issue_key}\nSummary: {f['summary']}\nStatus: {f['status']['name']}\n"
    result += f"Priority: {f['priority']['name'] if f.get('priority') else 'None'}\n"
    result += f"Assignee: {f['assignee']['displayName'] if f.get('assignee') else 'Unassigned'}\n"
    if f.get("description"):
        result += f"\nDescription:\n{f['description']}\n"
    return [TextContent(type="text", text=result)]


async def create_issue(args: dict) -> List[TextContent]:
    payload = {"fields": {"project": {"key": args["project_key"]}, "issuetype": {"name": args["issue_type"]}, "summary": args["summary"]}}
    if args.get("description"):
        payload["fields"]["description"] = {"type": "doc", "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": line}]} for line in args["description"].split("\n") if line.strip()]}
    resp = requests.post(f"{JIRA_URL}/rest/api/3/issue", auth=_auth(), json=payload)
    resp.raise_for_status()
    key = resp.json()["key"]
    return [TextContent(type="text", text=f"Created: {key}\nURL: {JIRA_URL}/browse/{key}")]


async def update_issue(args: dict) -> List[TextContent]:
    fields = {}
    if args.get("summary"): fields["summary"] = args["summary"]
    if args.get("description"): fields["description"] = args["description"]
    if args.get("assignee"): fields["assignee"] = {"accountId": args["assignee"]}
    if args.get("priority"): fields["priority"] = {"name": args["priority"]}
    resp = requests.put(f"{JIRA_URL}/rest/api/3/issue/{args['issue_key']}", auth=_auth(), json={"fields": fields})
    resp.raise_for_status()
    return [TextContent(type="text", text=f"Updated: {args['issue_key']}")]


async def add_comment(issue_key: str, comment: str) -> List[TextContent]:
    payload = {"body": {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": comment}]}]}}
    resp = requests.post(f"{JIRA_URL}/rest/api/3/issue/{issue_key}/comment", auth=_auth(), json=payload)
    resp.raise_for_status()
    return [TextContent(type="text", text=f"Comment added to {issue_key}")]


async def transition_issue(issue_key: str, transition: str) -> List[TextContent]:
    resp = requests.get(f"{JIRA_URL}/rest/api/3/issue/{issue_key}/transitions", auth=_auth())
    resp.raise_for_status()
    tid = None
    for t in resp.json().get("transitions", []):
        if t["name"].lower() == transition.lower():
            tid = t["id"]
            break
    if not tid:
        available = [t["name"] for t in resp.json().get("transitions", [])]
        return [TextContent(type="text", text=f"Transition '{transition}' not found. Available: {', '.join(available)}")]
    requests.post(f"{JIRA_URL}/rest/api/3/issue/{issue_key}/transitions", auth=_auth(), json={"transition": {"id": tid}}).raise_for_status()
    return [TextContent(type="text", text=f"Transitioned {issue_key} to: {transition}")]


async def assign_issue(issue_key: str, assignee: str) -> List[TextContent]:
    requests.put(f"{JIRA_URL}/rest/api/3/issue/{issue_key}", auth=_auth(), json={"fields": {"assignee": {"accountId": assignee}}}).raise_for_status()
    return [TextContent(type="text", text=f"Assigned {issue_key} to: {assignee}")]


async def get_transitions(issue_key: str) -> List[TextContent]:
    resp = requests.get(f"{JIRA_URL}/rest/api/3/issue/{issue_key}/transitions", auth=_auth())
    resp.raise_for_status()
    transitions = resp.json().get("transitions", [])
    if not transitions:
        return [TextContent(type="text", text=f"No transitions for {issue_key}")]
    result = f"Transitions for {issue_key}:\n\n"
    for t in transitions:
        result += f"• {t['name']} → {t.get('to', {}).get('name', '')}\n"
    return [TextContent(type="text", text=result)]


async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
