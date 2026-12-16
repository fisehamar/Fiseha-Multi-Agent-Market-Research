# Research MCP server

Tools: `web_search` (Google via SerpAPI), `fetch_page` (page text + timestamp), `check_link` (citation check).
Results are cached in `.cache/` and HTTP calls retry with exponential backoff.

```bash
uv run server.py          # http://127.0.0.1:8000/mcp (streamable HTTP)
uv run server.py --sse    # http://127.0.0.1:8000/sse (fallback)
bash scripts/smoke.sh     # curl tests, run while the server is up
```

Needs `SERPAPI_API_KEY` in the repo-root `.env`.
