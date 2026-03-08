# mcp-jenkins-server

A Model Context Protocol (MCP) server for Jenkins CI/CD. Lets AI assistants manage jobs, trigger builds, and search console output.

## Tools

| Tool | Description |
|------|-------------|
| `list_jobs` | List Jenkins jobs, optionally in a folder |
| `get_job_info` | Get job details |
| `build_job` | Trigger a build, returns queue ID |
| `get_build_info` | Get build info |
| `get_build_console` | Get build console output (with head/tail support) |
| `get_queue_info` | Get build queue |
| `get_recent_builds` | Get recent builds for a job |
| `search_console_output` | Search console output with context lines |
| `list_environments` | List detected environments from job names |

## Setup

```bash
git clone https://github.com/Mritunjaypratapsinghh/mcp-jenkins-server.git
cd mcp-jenkins-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `JENKINS_URL` | Yes | Jenkins server URL |
| `JENKINS_USER` | Yes | Jenkins username |
| `JENKINS_TOKEN` | Yes | Jenkins API token |

## MCP Configuration

```json
{
  "mcpServers": {
    "jenkins": {
      "command": "python",
      "args": ["path/to/mcp-jenkins-server/server.py"],
      "env": {
        "JENKINS_URL": "https://your-jenkins.com",
        "JENKINS_USER": "your-username",
        "JENKINS_TOKEN": "your-api-token"
      }
    }
  }
}
```

## License

MIT
