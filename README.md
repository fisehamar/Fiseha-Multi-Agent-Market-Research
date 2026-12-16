# Multi-Agent Market Research and GTM Planning

Four agents (Head Planner, Research, Analyst, Strategy) turn a product brief into a cited go-to-market plan in Google Docs. The same pipeline is built twice, in **n8n** and in **CrewAI**, and both share one **MCP research server**.

> Work in progress. Sections below are filled in as the build progresses.

## Repository layout
| Path | Contents |
| --- | --- |
| `mcp-server/` | Research MCP server (web_search, fetch_page, check_link) |
| `n8n/workflows/` | Exported n8n workflow JSON |
| `crewai/` | CrewAI project (uv structure) |
| `shared/` | Briefs, evidence schema, GTM template, rubric, golden files |
| `docs/` | Setup, test notes, comparison, screenshots, samples |

## Architecture
_TODO: diagram and description of the four agents and the MCP server._

## Setup
See [docs/setup.md](docs/setup.md). Copy `.env.example` to `.env` and fill in the keys.

## How to run
1. MCP server: `cd mcp-server && uv run server.py`
2. n8n: _TODO_
3. CrewAI: _TODO_

## Testing
See [docs/test-notes.md](docs/test-notes.md).

## n8n vs CrewAI comparison
_TODO_
