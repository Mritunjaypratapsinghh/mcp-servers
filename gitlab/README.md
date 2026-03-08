# mcp-gitlab-server

A Model Context Protocol (MCP) server for GitLab. Lets AI assistants manage projects, issues, merge requests, and pipelines.

## Tools

| Tool | Description |
|------|-------------|
| `connect_gitlab` | Connect to a GitLab instance |
| `list_projects` | List GitLab projects |
| `get_project` | Get project details |
| `list_issues` | List project issues |
| `create_issue` | Create a new issue |
| `list_merge_requests` | List merge requests |
| `get_pipelines` | Get project pipelines |
| `create_merge_request` | Create a new merge request |

## Setup

```bash
git clone https://github.com/Mritunjaypratapsinghh/mcp-gitlab-server.git
cd mcp-gitlab-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GITLAB_URL` | No | GitLab instance URL (or use `connect_gitlab` tool) |
| `GITLAB_TOKEN` | No | GitLab personal access token |

## MCP Configuration

```json
{
  "mcpServers": {
    "gitlab": {
      "command": "python",
      "args": ["path/to/mcp-gitlab-server/server.py"],
      "env": {
        "GITLAB_URL": "https://gitlab.example.com",
        "GITLAB_TOKEN": "your-access-token"
      }
    }
  }
}
```

## License

MIT
