"""Minimal stdio JSON-RPC 2.0 MCP Server implementation (zero dependencies)."""

from __future__ import annotations

import json
import sys
from typing import Any, Callable, Dict, List

from persian_mcp_server import __version__
from persian_mcp_server.utils import (
    convert_currency,
    gregorian_to_jalali,
    jalali_to_gregorian,
    jalali_today,
    normalize_persian_text,
    number_to_persian_words,
    validate_iran_iban,
    validate_iran_national_code,
)

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "jalali_today",
        "description": "Get today's date in both Gregorian and Jalali (Shamsi) formats.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "gregorian_to_jalali",
        "description": "Convert a Gregorian date (year, month, day) to Jalali (Shamsi).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "year": {"type": "integer"},
                "month": {"type": "integer"},
                "day": {"type": "integer"},
            },
            "required": ["year", "month", "day"],
        },
    },
    {
        "name": "jalali_to_gregorian",
        "description": "Convert a Jalali (Shamsi) date (year, month, day) to Gregorian.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "year": {"type": "integer"},
                "month": {"type": "integer"},
                "day": {"type": "integer"},
            },
            "required": ["year", "month", "day"],
        },
    },
    {
        "name": "validate_iran_national_code",
        "description": "Validate a 10-digit Iranian National Code (کد ملی).",
        "inputSchema": {
            "type": "object",
            "properties": {"code": {"type": "string"}},
            "required": ["code"],
        },
    },
    {
        "name": "validate_iran_iban",
        "description": "Validate an Iranian IBAN / Sheba number (شبا).",
        "inputSchema": {
            "type": "object",
            "properties": {"iban": {"type": "string"}},
            "required": ["iban"],
        },
    },
    {
        "name": "convert_toman_rial",
        "description": "Convert between Iranian Toman and Rial with formatted Persian words.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "amount": {"type": "integer"},
                "from_unit": {"type": "string", "enum": ["toman", "rial"], "default": "toman"},
            },
            "required": ["amount"],
        },
    },
    {
        "name": "number_to_persian_words",
        "description": "Spell an integer in Persian words.",
        "inputSchema": {
            "type": "object",
            "properties": {"value": {"type": "integer"}},
            "required": ["value"],
        },
    },
    {
        "name": "normalize_persian_text",
        "description": "Normalize Arabic variants, diacritics, tatweel, and digits in Persian text.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "ascii_digits": {"type": "boolean", "default": True},
            },
            "required": ["text"],
        },
    },
]


def call_tool(name: str, args: Dict[str, Any]) -> Any:
    handlers: Dict[str, Callable[[Dict[str, Any]], Any]] = {
        "jalali_today": lambda a: jalali_today(),
        "gregorian_to_jalali": lambda a: {
            "jalali": "/".join(
                f"{x:02d}" if i > 0 else f"{x:04d}"
                for i, x in enumerate(gregorian_to_jalali(int(a["year"]), int(a["month"]), int(a["day"])))
            )
        },
        "jalali_to_gregorian": lambda a: {
            "gregorian": "-".join(
                f"{x:02d}" if i > 0 else f"{x:04d}"
                for i, x in enumerate(jalali_to_gregorian(int(a["year"]), int(a["month"]), int(a["day"])))
            )
        },
        "validate_iran_national_code": lambda a: {"valid": validate_iran_national_code(str(a["code"]))},
        "validate_iran_iban": lambda a: {"valid": validate_iran_iban(str(a["iban"]))},
        "convert_toman_rial": lambda a: convert_currency(int(a["amount"]), str(a.get("from_unit", "toman"))),
        "number_to_persian_words": lambda a: {"words": number_to_persian_words(int(a["value"]))},
        "normalize_persian_text": lambda a: {
            "normalized": normalize_persian_text(str(a["text"]), bool(a.get("ascii_digits", True)))
        },
    }
    if name not in handlers:
        raise KeyError(f"Unknown tool: {name}")
    return handlers[name](args)


def handle_request(msg: Dict[str, Any]) -> Dict[str, Any] | None:
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "persian-mcp-server", "version": __version__},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        try:
            output = call_tool(params.get("name", ""), params.get("arguments") or {})
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(output, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": str(exc)}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
