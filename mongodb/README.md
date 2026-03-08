# mcp-mongodb-server

A Model Context Protocol (MCP) server for MongoDB. Lets AI assistants query, insert, update, and aggregate documents.

## Tools

| Tool | Description |
|------|-------------|
| `connect` | Connect to a MongoDB instance |
| `list_databases` | List all databases |
| `list_collections` | List collections in a database |
| `find` | Find documents with query and limit |
| `insert` | Insert a document |
| `update` | Update documents matching a query |
| `delete` | Delete documents matching a query |
| `aggregate` | Run an aggregation pipeline |

## Setup

```bash
git clone https://github.com/Mritunjaypratapsinghh/mcp-mongodb-server.git
cd mcp-mongodb-server
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `MONGODB_URI` | No | MongoDB connection URI (default: `mongodb://localhost:27017`) |
| `MONGODB_DATABASE` | No | Default database name (default: `test`) |

## MCP Configuration

```json
{
  "mcpServers": {
    "mongodb": {
      "command": "python",
      "args": ["path/to/mcp-mongodb-server/server.py"],
      "env": {
        "MONGODB_URI": "mongodb://user:pass@host:27017",
        "MONGODB_DATABASE": "mydb"
      }
    }
  }
}
```

## License

MIT
