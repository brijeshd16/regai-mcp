"""Minimal zero-dependency stdio MCP server for figcheck, pkgqual, and releaseproof."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = "2024-11-05"

TOOLS = [
    {
        "name": "figcheck_verify",
        "description": "Verify that every number in a RAG answer appears in the sources its sentence cites.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "answer": {"type": "string", "description": "Generated answer text with citation markers like [1]."},
                "sources": {
                    "type": "object",
                    "additionalProperties": {"type": "string"},
                    "description": "Map of source IDs to source text.",
                },
            },
            "required": ["answer", "sources"],
        },
    },
    {
        "name": "pkgqual_assess",
        "description": "Qualify a Python package for regulated/GxP use from PyPI, OSV, and deps.dev.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "package": {"type": "string", "description": "Package requirement, e.g. pandas==2.2.3."},
                "impact": {"type": "string", "enum": ["low", "medium", "high"], "default": "medium"},
            },
            "required": ["package"],
        },
    },
    {
        "name": "releaseproof_collect",
        "description": "Generate a signable compliance evidence pack for a git repository.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo": {"type": "string", "description": "Path to git repository", "default": "."},
                "release": {"type": "string", "description": "Release version or label"},
                "framework": {"type": "string", "enum": ["general", "eu-ai-act", "gxp"], "default": "general"},
            },
        },
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "figcheck_verify":
        from figcheck import check

        report = check(args["answer"], args["sources"])
        return report.to_dict()

    if name == "pkgqual_assess":
        from pkgqual.assess import assess, parse_requirement
        from pkgqual.report import record
        from pkgqual.sources import Sources

        parsed = parse_requirement(args["package"])
        if not parsed:
            raise ValueError(f"Invalid package requirement: {args['package']}")
        pkg_name, version = parsed
        sources = Sources()
        a = assess(pkg_name, version, args.get("impact", "medium"), sources)
        return record([a], sources)

    if name == "releaseproof_collect":
        from releaseproof.collector import build_pack

        return build_pack(
            Path(args.get("repo", ".")),
            release_name=args.get("release"),
            framework=args.get("framework", "general"),
        )

    raise ValueError(f"Unknown tool: {name}")


def handle_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized" or req_id is None:
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "regai-mcp", "version": "0.1.0"},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            data = _call_tool(name, arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(data, indent=2)}]},
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True},
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
