# mcp-grafana-server

A Model Context Protocol (MCP) server for Grafana. Lets AI assistants browse dashboards, query data sources, and check alerts.

## Tools

| Tool | Description |
|------|-------------|
| `connect_grafana` | Connect to a Grafana instance |
| `list_dashboards` | List all dashboards |
| `get_dashboard` | Get dashboard by UID |
| `list_datasources` | List all data sources |
| `get_alerts` | Get alert rules |
| `query_datasource` | Query a data source |
| `get_folders` | List all folders |

## Setup

```bash
git clone https://github.com/Mritunjaypratapsinghh/mcp-grafana-server.git
cd mcp-grafana-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GRAFANA_URL` | No | Grafana instance URL (or use `connect_grafana` tool) |
| `GRAFANA_API_KEY` | No | Grafana API key |

## MCP Configuration

```json
{
  "mcpServers": {
    "grafana": {
      "command": "python",
      "args": ["path/to/mcp-grafana-server/server.py"],
      "env": {
        "GRAFANA_URL": "https://your-grafana.com",
        "GRAFANA_API_KEY": "your-api-key"
      }
    }
  }
}
```

## License

MIT
