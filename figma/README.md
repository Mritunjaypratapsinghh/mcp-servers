# mcp-figma-server

A Model Context Protocol (MCP) server for Figma. Lets AI assistants read design data, export images, and inspect components.

## Tools

| Tool | Description |
|------|-------------|
| `get_figma_data` | Get simplified design data (optimized for AI) |
| `get_figma_images` | Export images from Figma nodes |
| `get_figma_components` | Get all components (names and IDs) |
| `get_figma_styles` | Get design tokens (colors, typography) |
| `get_file_comments` | Get all comments from a file |

## Setup

```bash
git clone https://github.com/Mritunjaypratapsinghh/mcp-figma-server.git
cd mcp-figma-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `FIGMA_API_TOKEN` | Yes | Figma personal access token |

## MCP Configuration

```json
{
  "mcpServers": {
    "figma": {
      "command": "python",
      "args": ["path/to/mcp-figma-server/server.py"],
      "env": {
        "FIGMA_API_TOKEN": "your-figma-token"
      }
    }
  }
}
```

## License

MIT
