#!/usr/bin/env python3
import os
import time
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("figma")

FIGMA_API_TOKEN = os.environ.get("FIGMA_API_TOKEN")
FIGMA_API_BASE = "https://api.figma.com/v1"

# Simple cache: key -> (data, timestamp)
_cache = {}
CACHE_TTL = 600  # 10 minutes


def figma_request(endpoint: str) -> dict:
    now = time.time()
    if endpoint in _cache:
        data, ts = _cache[endpoint]
        if now - ts < CACHE_TTL:
            return data
    headers = {"X-Figma-Token": FIGMA_API_TOKEN}
    with httpx.Client(timeout=60) as client:
        resp = client.get(f"{FIGMA_API_BASE}{endpoint}", headers=headers)
        resp.raise_for_status()
        data = resp.json()
    _cache[endpoint] = (data, now)
    return data


def simplify_node(node: dict, depth: int = 0, max_depth: int = 2, max_children: int = 15) -> dict:
    """Strip heavy properties, keep only what matters."""
    ntype = node.get("type", "")
    name = node.get("name", "")

    # Skip invisible/hidden nodes
    if node.get("visible") is False:
        return None

    result = {"name": name, "type": ntype}

    # Only add id for important nodes
    if ntype in ("FRAME", "COMPONENT", "INSTANCE", "SECTION"):
        result["id"] = node.get("id")

    # Text content - most important
    if node.get("characters"):
        result["text"] = node["characters"][:200]
        style = node.get("style", {})
        if style:
            result["font"] = f"{style.get('fontFamily','')} {style.get('fontSize','')} w{style.get('fontWeight','')}"

    # Size only (skip position)
    bbox = node.get("absoluteBoundingBox")
    if bbox and ntype in ("FRAME", "COMPONENT", "INSTANCE", "SECTION", "RECTANGLE"):
        result["size"] = f"{round(bbox['width'])}x{round(bbox['height'])}"

    # Layout
    if node.get("layoutMode"):
        result["layout"] = node["layoutMode"]

    # Fill color (compact)
    for fill in node.get("fills", []):
        if fill.get("type") == "SOLID" and fill.get("visible", True):
            c = fill["color"]
            result["fill"] = f"#{int(c['r']*255):02x}{int(c['g']*255):02x}{int(c['b']*255):02x}"
            break

    # Children (depth + count limited)
    children = [c for c in node.get("children", []) if c.get("visible", True) is not False]
    if children:
        if depth < max_depth:
            simplified = [simplify_node(c, depth + 1, max_depth, max_children) for c in children[:max_children]]
            result["children"] = [c for c in simplified if c is not None]
            if len(children) > max_children:
                result["moreChildren"] = len(children) - max_children
        else:
            result["childCount"] = len(children)

    return result


@mcp.tool()
def get_figma_data(file_key: str, node_id: str = "", depth: int = 1) -> dict:
    """Get simplified Figma design data - optimized for AI consumption.

    Args:
        file_key: Figma file key from URL
        node_id: Optional node ID (e.g., '1018-644'). If empty, returns file overview.
        depth: Max depth of children to return (default 1, max 4)
    """
    depth = min(depth, 4)
    if node_id:
        raw = figma_request(f"/files/{file_key}/nodes?ids={node_id}&depth={min(depth+1, 5)}")
        nodes = raw.get("nodes", {})
        result = {}
        for nid, ndata in nodes.items():
            doc = ndata.get("document", {})
            result[nid] = simplify_node(doc, max_depth=depth)
        return {"nodes": result}
    else:
        raw = figma_request(f"/files/{file_key}?depth=1")
        doc = raw.get("document", {})
        return {
            "name": raw.get("name"),
            "lastModified": raw.get("lastModified"),
            "pages": [{"id": p["id"], "name": p["name"], "childCount": len(p.get("children", []))}
                      for p in doc.get("children", [])]
        }


@mcp.tool()
def get_figma_images(file_key: str, node_ids: str, format: str = "png", scale: float = 1.0) -> dict:
    """Export images from Figma nodes

    Args:
        file_key: Figma file key
        node_ids: Comma-separated node IDs
        format: Export format (png, jpg, svg, pdf)
        scale: Image scale (0.01 to 4)
    """
    return figma_request(f"/images/{file_key}?ids={node_ids}&format={format}&scale={scale}")


@mcp.tool()
def get_figma_components(file_key: str) -> dict:
    """Get all components from a Figma file (names and IDs only)

    Args:
        file_key: Figma file key
    """
    raw = figma_request(f"/files/{file_key}?depth=1")
    meta = raw.get("components", {})
    return {
        "components": [{"id": k, "name": v.get("name"), "description": v.get("description", "")}
                       for k, v in meta.items()],
        "count": len(meta)
    }


@mcp.tool()
def get_figma_styles(file_key: str) -> dict:
    """Get design tokens (colors, typography) from a Figma file

    Args:
        file_key: Figma file key
    """
    raw = figma_request(f"/files/{file_key}?depth=1")
    styles = raw.get("styles", {})
    return {
        "styles": [{"id": k, "name": v.get("name"), "type": v.get("styleType")}
                    for k, v in styles.items()],
        "count": len(styles)
    }


@mcp.tool()
def get_file_comments(file_key: str) -> dict:
    """Get all comments from a Figma file

    Args:
        file_key: Figma file key
    """
    return figma_request(f"/files/{file_key}/comments")


if __name__ == "__main__":
    mcp.run(transport="stdio")
