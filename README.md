# MCP Servers

A collection of [Model Context Protocol](https://modelcontextprotocol.io) (MCP) servers built with Python. Each server connects AI assistants to a different service.

## Servers

| Server | Tools | Description |
|--------|-------|-------------|
| [Jenkins](jenkins/) | 9 | Manage jobs, trigger builds, search console output |
| [Figma](figma/) | 5 | Read designs, export images, inspect components |
| [Jira](jira/) | 8 | Search, create, update, and transition issues |
| [MongoDB](mongodb/) | 8 | Query, insert, update, aggregate documents |
| [HTTP Client](http-client/) | 7 | Make API requests, save/replay, manage environments |
| [Grafana](grafana/) | 7 | Browse dashboards, query data sources, check alerts |
| [GitLab](gitlab/) | 8 | Manage projects, issues, MRs, and pipelines |

## Quick Start

```bash
# Pick a server
cd jenkins

# Set up
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Run
python server.py
```

## Configuration

Each server is configured via environment variables. Add to your MCP client config:

```json
{
  "mcpServers": {
    "jenkins": {
      "command": "python",
      "args": ["path/to/mcp-servers/jenkins/server.py"],
      "env": {
        "JENKINS_URL": "https://your-jenkins.com",
        "JENKINS_USER": "username",
        "JENKINS_TOKEN": "api-token"
      }
    }
  }
}
```

See each server's README for specific environment variables.

## Tech Stack

- Python 3.10+
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (FastMCP)
- httpx, python-jenkins, pymongo, requests

## License

MIT
