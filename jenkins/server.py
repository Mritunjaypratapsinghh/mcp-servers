#!/usr/bin/env python3
import os
import jenkins
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("jenkins")


def get_client():
    j = jenkins.Jenkins(
        os.environ["JENKINS_URL"],
        username=os.environ.get("JENKINS_USER"),
        password=os.environ.get("JENKINS_TOKEN"),
    )
    j._session.verify = False
    return j


@mcp.tool()
def list_jobs(folder: str = "") -> list:
    """List Jenkins jobs, optionally in a folder"""
    import urllib3
    urllib3.disable_warnings()
    return get_client().get_jobs(folder_depth=2 if not folder else None, folder_depth_per_request=10)


@mcp.tool()
def get_job_info(name: str) -> dict:
    """Get job details"""
    return get_client().get_job_info(name)


@mcp.tool()
def build_job(name: str, parameters: dict = None) -> int:
    """Trigger a build, returns queue ID"""
    return get_client().build_job(name, parameters or {})


@mcp.tool()
def get_build_info(name: str, number: int) -> dict:
    """Get build info"""
    return get_client().get_build_info(name, number)


@mcp.tool()
def get_build_console(name: str, number: int, lines: int = None, tail: bool = True) -> str:
    """Get build console output

    Args:
        name: Job name
        number: Build number
        lines: Number of lines to return (default: all)
        tail: If True, return last N lines; if False, return first N lines
    """
    output = get_client().get_build_console_output(name, number)
    if lines:
        output_lines = output.splitlines()
        return "\n".join(output_lines[-lines:] if tail else output_lines[:lines])
    return output


@mcp.tool()
def get_queue_info() -> list:
    """Get build queue"""
    return get_client().get_queue_info()


@mcp.tool()
def get_recent_builds(name: str, count: int = 10) -> list:
    """Get recent builds for a job

    Args:
        name: Job name
        count: Number of recent builds to return (default: 10, max: 50)
    """
    count = min(count, 50)
    job_info = get_client().get_job_info(name)
    builds = job_info.get("builds", [])[:count]
    result = []
    for build in builds:
        info = get_client().get_build_info(name, build["number"])
        result.append({
            "number": build["number"],
            "result": info.get("result"),
            "duration": info.get("duration"),
            "timestamp": info.get("timestamp"),
            "url": info.get("url"),
        })
    return result


@mcp.tool()
def search_console_output(name: str, number: int, pattern: str, context_lines: int = 3) -> list:
    """Search for pattern in console output and return matching lines with context

    Args:
        name: Job name
        number: Build number
        pattern: String to search for (case-insensitive)
        context_lines: Number of lines before/after match to include
    """
    output = get_client().get_build_console_output(name, number)
    lines = output.splitlines()
    matches = []
    pattern_lower = pattern.lower()
    for i, line in enumerate(lines):
        if pattern_lower in line.lower():
            start = max(0, i - context_lines)
            end = min(len(lines), i + context_lines + 1)
            matches.append({"line_number": i + 1, "context": "\n".join(lines[start:end])})
    return matches


if __name__ == "__main__":
    mcp.run()
