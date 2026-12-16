"""Research MCP server: web_search (SerpAPI), fetch_page and check_link tools.

Run:  uv run server.py          -> streamable HTTP at http://127.0.0.1:8000/mcp
      uv run server.py --sse    -> SSE at http://127.0.0.1:8000/sse (older clients)
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer  # mcp SDK v2 (v1 was mcp.server.fastmcp.FastMCP)
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

load_dotenv(Path(__file__).resolve().parents[1] / ".env")  # repo-root .env
SERPAPI_KEY = os.getenv("SERPAPI_API_KEY", "")
PORT = int(os.getenv("MCP_PORT", "8000"))
CACHE = Path(__file__).parent / ".cache"
CACHE.mkdir(exist_ok=True)

mcp = MCPServer("research")  # in v2, host/port/http options go to run()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _cache(key):
    path = CACHE / f"{hashlib.sha256(key.encode()).hexdigest()}.json"
    return (json.loads(path.read_text()) if path.exists() else None), path


class Retryable(Exception):
    pass


@retry(retry=retry_if_exception_type((Retryable, httpx.TransportError)),
       wait=wait_exponential(min=1, max=20), stop=stop_after_attempt(4), reraise=True)
def _get(url, **params):
    r = httpx.get(url, params=params, timeout=20, follow_redirects=True,
                  headers={"User-Agent": "market-research-bot/0.1"})
    if r.status_code == 429 or r.status_code >= 500:
        raise Retryable(f"{r.status_code} from {url}")  # triggers exponential backoff
    return r


@mcp.tool()
def web_search(query: str, num_results: int = 5) -> dict:
    """Search Google through SerpAPI. Returns title, link and snippet for each result."""
    if not SERPAPI_KEY:
        return {"query": query, "error": "SERPAPI_API_KEY is not set in the repo-root .env file"}
    cached, path = _cache(f"search:{query}:{num_results}")
    if cached:
        return cached | {"cached": True}
    r = _get("https://serpapi.com/search.json", engine="google", q=query,
             num=num_results, api_key=SERPAPI_KEY)
    r.raise_for_status()
    results = [{"title": o.get("title"), "link": o.get("link"), "snippet": o.get("snippet")}
               for o in r.json().get("organic_results", [])[:num_results]]
    out = {"query": query, "retrieved_at": _now(), "results": results}
    path.write_text(json.dumps(out))
    return out


@mcp.tool()
def fetch_page(url: str, max_chars: int = 4000) -> dict:
    """Fetch a web page. Returns its title, main text (truncated), HTTP status and retrieval time."""
    cached, path = _cache(f"page:{url}")
    if cached:
        return cached | {"cached": True}
    try:
        r = _get(url)
    except Exception as e:
        return {"url": url, "ok": False, "error": str(e), "retrieved_at": _now()}
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    out = {"url": str(r.url), "ok": r.status_code == 200, "status": r.status_code,
           "title": soup.title.string.strip() if soup.title and soup.title.string else "",
           "text": " ".join(soup.get_text(" ").split())[:max_chars], "retrieved_at": _now()}
    if out["ok"]:
        path.write_text(json.dumps(out))  # page snapshot with timestamp
    return out


@mcp.tool()
def check_link(url: str) -> dict:
    """Check whether a URL is reachable. Use it to validate every citation."""
    try:
        r = httpx.head(url, timeout=10, follow_redirects=True)
        if r.status_code >= 400:
            r = httpx.get(url, timeout=15, follow_redirects=True)
        return {"url": url, "ok": r.status_code < 400, "status": r.status_code}
    except Exception as e:
        return {"url": url, "ok": False, "error": str(e)}


if __name__ == "__main__":
    if "--sse" in sys.argv:
        print(f"Research MCP server (SSE) on http://127.0.0.1:{PORT}/sse", flush=True)
        mcp.run(transport="sse", host="127.0.0.1", port=PORT, sse_path="/sse")
    else:
        print(f"Research MCP server on http://127.0.0.1:{PORT}/mcp", flush=True)
        mcp.run(transport="streamable-http", host="127.0.0.1", port=PORT,
                stateless_http=True, json_response=True, streamable_http_path="/mcp")
