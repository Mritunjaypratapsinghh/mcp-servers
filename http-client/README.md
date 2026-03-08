# mcp-http-client-server

A Model Context Protocol (MCP) server that acts as an HTTP client. Lets AI assistants make API requests, save/replay requests, and manage environments.

## Tools

| Tool | Description |
|------|-------------|
| `http_request` | Make HTTP requests (GET/POST/PUT/DELETE/PATCH) |
| `get_history` | Get recent request history |
| `set_environment` | Set environment config (base_url, headers) |
| `list_environments` | List all environments |
| `save_request` | Save a request for reuse |
| `run_saved` | Run a saved request |
| `list_saved` | List saved requests |

## Setup

```bash
git clone https://github.com/Mritunjaypratapsinghh/mcp-http-client-server.git
cd mcp-http-client-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## MCP Configuration

```json
{
  "mcpServers": {
    "http-client": {
      "command": "python",
      "args": ["path/to/mcp-http-client-server/server.py"]
    }
  }
}
```

## License

MIT
