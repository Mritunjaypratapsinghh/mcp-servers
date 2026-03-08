# mcp-jira-server

A Model Context Protocol (MCP) server for Jira Cloud. Lets AI assistants search, create, update, and transition issues.

## Tools

| Tool | Description |
|------|-------------|
| `search_issues` | Search issues using JQL |
| `get_issue` | Get issue details |
| `create_issue` | Create a new issue |
| `update_issue` | Update issue fields |
| `add_comment` | Add a comment to an issue |
| `transition_issue` | Transition issue to a new status |
| `assign_issue` | Assign issue to a user |
| `get_transitions` | Get available transitions |

## Setup

```bash
git clone https://github.com/Mritunjaypratapsinghh/mcp-jira-server.git
cd mcp-jira-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `JIRA_URL` | Yes | Jira instance URL (e.g., `https://yourorg.atlassian.net`) |
| `JIRA_USERNAME` | Yes | Jira username/email |
| `JIRA_API_TOKEN` | Yes | Jira API token |

## MCP Configuration

```json
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["path/to/mcp-jira-server/server.py"],
      "env": {
        "JIRA_URL": "https://yourorg.atlassian.net",
        "JIRA_USERNAME": "your-email@example.com",
        "JIRA_API_TOKEN": "your-api-token"
      }
    }
  }
}
```

## License

MIT
