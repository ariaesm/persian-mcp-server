# persian-mcp-server

[![CI](https://github.com/ariaesm/persian-mcp-server/actions/workflows/ci.yml/badge.svg)](https://github.com/ariaesm/persian-mcp-server/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#)

A **zero-dependency Model Context Protocol (MCP) server** giving AI assistants (Claude Desktop, Cursor, Antigravity) accurate Persian & Iranian developer utilities over stdio JSON-RPC 2.0.

## Tools Included

| Tool | Description |
| :--- | :--- |
| `jalali_today` | Current date in Gregorian and Jalali (Shamsi) |
| `gregorian_to_jalali` | Convert Gregorian `(Y, M, D)` to Jalali |
| `jalali_to_gregorian` | Convert Jalali `(Y, M, D)` to Gregorian |
| `validate_iran_national_code` | Modulo-11 checksum validation for Iranian کد ملی |
| `validate_iran_iban` | ISO 13616 mod-97 validation for Iranian Sheba (`IR...`) |
| `convert_toman_rial` | Toman ↔ Rial conversion with Persian digits & words |
| `number_to_persian_words` | Spell integers into Persian words |
| `normalize_persian_text` | Unify Arabic/Persian letters (`ي/ك/ة`), diacritics & digits |

## Quickstart

```bash
git clone https://github.com/ariaesm/persian-mcp-server.git
cd persian-mcp-server
PYTHONPATH=src python3 -m persian_mcp_server.server
```

### MCP Client Configuration

```json
{
  "mcpServers": {
    "persian-utils": {
      "command": "python3",
      "args": ["-m", "persian_mcp_server.server"],
      "env": {
        "PYTHONPATH": "/path/to/persian-mcp-server/src"
      }
    }
  }
}
```

## Running Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT © Aria Esmaeilzadeh
