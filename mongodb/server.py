#!/usr/bin/env python3
import os
from mcp.server.fastmcp import FastMCP
from pymongo import MongoClient

mcp = FastMCP("mongodb")
clients: dict[str, MongoClient] = {}

MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DATABASE = os.environ.get("MONGODB_DATABASE", "test")


@mcp.tool()
def connect(name: str = "default", uri: str = None) -> dict:
    """Connect to MongoDB instance"""
    clients[name] = MongoClient(uri or MONGODB_URI)
    return {"connected": name}


@mcp.tool()
def list_databases(conn: str = "default") -> list:
    """List all databases"""
    return clients[conn].list_database_names()


@mcp.tool()
def list_collections(conn: str = "default", db: str = None) -> list:
    """List collections in database"""
    return clients[conn][db or MONGODB_DATABASE].list_collection_names()


@mcp.tool()
def find(conn: str = "default", db: str = None, collection: str = None, query: dict = None, limit: int = 10) -> list:
    """Find documents"""
    return list(clients[conn][db or MONGODB_DATABASE][collection].find(query or {}, {"_id": 0}).limit(limit))


@mcp.tool()
def insert(conn: str, db: str, collection: str, doc: dict) -> dict:
    """Insert document"""
    result = clients[conn][db][collection].insert_one(doc)
    return {"inserted_id": str(result.inserted_id)}


@mcp.tool()
def update(conn: str, db: str, collection: str, query: dict, update: dict) -> dict:
    """Update documents"""
    result = clients[conn][db][collection].update_many(query, {"$set": update})
    return {"matched": result.matched_count, "modified": result.modified_count}


@mcp.tool()
def delete(conn: str, db: str, collection: str, query: dict) -> dict:
    """Delete documents"""
    result = clients[conn][db][collection].delete_many(query)
    return {"deleted": result.deleted_count}


@mcp.tool()
def aggregate(conn: str, db: str, collection: str, pipeline: list) -> list:
    """Run aggregation pipeline"""
    return list(clients[conn][db][collection].aggregate(pipeline))


if __name__ == "__main__":
    mcp.run(transport="stdio")
