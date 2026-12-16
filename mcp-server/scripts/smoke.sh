#!/usr/bin/env bash
# Smoke tests for the research MCP server. Start it first: uv run server.py
URL=${MCP_URL:-http://localhost:8000/mcp}
H=(-H "Content-Type: application/json" -H "Accept: application/json, text/event-stream")

echo "== initialize"
curl -s "$URL" "${H[@]}" -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}' | python3 -m json.tool

echo "== tools/list"
curl -s "$URL" "${H[@]}" -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | python3 -m json.tool

echo "== tools/call web_search"
curl -s "$URL" "${H[@]}" -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"web_search","arguments":{"query":"AI meeting notes software pricing","num_results":3}}}' | python3 -m json.tool

echo "== tools/call check_link"
curl -s "$URL" "${H[@]}" -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"check_link","arguments":{"url":"https://www.example.com"}}}' | python3 -m json.tool
