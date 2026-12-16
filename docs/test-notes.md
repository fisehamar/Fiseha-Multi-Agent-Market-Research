# Test notes and error log

## Error log
| Date | Component | Problem | Cause | Fix |
| --- | --- | --- | --- | --- |
| 2026-12-16 | MCP server | `ModuleNotFoundError: mcp.server.fastmcp` risk / server printed nothing | mcp SDK 2.x renamed FastMCP to MCPServer; server.py was empty on disk | Rewrote server.py for the v2 API and saved it |

## Test runs
| Date | What | Command / node | Result |
| --- | --- | --- | --- |
