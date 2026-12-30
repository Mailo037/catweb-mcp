# catweb-mcp

> **There is a newer MCP server for CatWeb in [catweb-docs](https://github.com/Mailo037/catweb-docs/tree/main/mcp).** It has the same tools, reads single sections of the docs, and needs no hosted server:
>
> ```bash
> claude mcp add --scope user catweb -- npx -y --allow-remote=root https://mailo037.github.io/catweb-docs/mcp/catweb-mcp.tgz
> ```
>
> Use this one if your app can only connect to a URL.

An MCP (Model Context Protocol) server that exposes search over [catweb-docs](https://github.com/Mailo037/catweb-docs) so AI agents can find the right docs and templates without crawling everything: the CatDocs, JSONScript, UIGPT and Assets documents, and the community templates (JSON + upload codes) with their metadata.

The server downloads a tarball of the repo on startup (one HTTP call, ~1–3s), extracts it to a local cache, and indexes the frontmatter of every template's `info.md`. Queries then run instantly against the in-memory index. While the docs repo has no `library/` folder, the templates come from their old home, [catweb-additional-resources](https://github.com/Mailo037/catweb-additional-resources).

## Tools

| Tool | What it does |
|------|--------------|
| `search(query, kind, limit)` | Fuzzy search across templates and docs |
| `find_templates(tag, author, type, source, category, limit)` | Filter templates by metadata |
| `get_template(slug)` | Full content of one template (info + JSON + credits) |
| `get_doc(name)` | Full content of a doc file (`CatDocs`, `JSONScript`, `UIGPT`, `Assets`, `AGENTS`, …) |
| `list_tags()` | All tags with counts |
| `list_authors()` | All authors with counts |
| `check_for_updates()` | Compare cached commit SHA against GitHub (cheap, no download) |
| `refresh(force=False)` | Re-download repos whose SHA changed (or all if `force=True`) |
| `stats()` | Index stats and cache info |

## Hosted public server

A publicly hosted instance is available — no installation needed:

```
https://catweb-mcp.next-aether.cloud/sse
```

Open access, no auth required. The server only reads public GitHub tarballs.

### Use in Claude Code

```bash
claude mcp add --transport sse catweb https://catweb-mcp.next-aether.cloud/sse
```

Or add manually to `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "catweb": {
      "type": "sse",
      "url": "https://catweb-mcp.next-aether.cloud/sse"
    }
  }
}
```

### Use in Claude Desktop

`%APPDATA%\Claude\claude_desktop_config.json` (Windows) or `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "catweb": {
      "type": "sse",
      "url": "https://catweb-mcp.next-aether.cloud/sse"
    }
  }
}
```

---

## Install

```bash
# from source
git clone https://github.com/Mailo037/catweb-mcp
cd catweb-mcp
pip install .
```

Or with `pipx` / `uv`:

```bash
pipx install git+https://github.com/Mailo037/catweb-mcp
# or
uv tool install git+https://github.com/Mailo037/catweb-mcp
```

## Configure in Claude Code

Add this to your user-level MCP config (`~/.claude/settings.json` or via `claude mcp add`):

```json
{
  "mcpServers": {
    "catweb": {
      "command": "catweb-mcp"
    }
  }
}
```

Or via CLI:

```bash
claude mcp add catweb catweb-mcp
```

## Configure in Claude Desktop

`%APPDATA%\Claude\claude_desktop_config.json` (Windows) or `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "catweb": {
      "command": "catweb-mcp"
    }
  }
}
```

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `CATWEB_DOCS_REPO` | `Mailo037/catweb-docs` | override docs repo (e.g. for forks) |
| `CATWEB_RESOURCES_REPO` | `Mailo037/catweb-additional-resources` | old template repo, only used while the docs repo has no `library/` |
| `CATWEB_MCP_CACHE` | `%LOCALAPPDATA%\catweb-mcp` / `~/.cache/catweb-mcp` | cache directory |
| `GITHUB_TOKEN` | (unset) | raises GitHub rate limit from 60/hr to 5000/hr |
| `CATWEB_MCP_TRANSPORT` | `stdio` | set to `sse` or `streamable-http` for HTTP mode |
| `CATWEB_MCP_HOST` | `127.0.0.1` | bind address for HTTP transports |
| `CATWEB_MCP_PORT` | `8000` | port for HTTP transports |

## Self-hosting

```bash
git clone https://github.com/Mailo037/catweb-mcp
cd catweb-mcp

# Set transport and bind address
export CATWEB_MCP_TRANSPORT=sse
export CATWEB_MCP_HOST=0.0.0.0
export CATWEB_MCP_PORT=8080

pip install .
catweb-mcp
# → Uvicorn running on http://0.0.0.0:8080
# SSE endpoint: http://<your-host>:8080/sse
```

Or with Docker (includes a ready-made `docker-compose.yml` for Traefik + Let's Encrypt).

## Example queries

Once configured, ask Claude things like:

- *"Search for a typewriter effect template"* → `search("typewriter")`
- *"Show me all templates tagged 'UI' from Jexx"* → `find_templates(tag="UI", author="Jexx")`
- *"Get the JSON for gif-runner"* → `get_template("gif-runner")`
- *"What does the JSONScript Action ID 88 do?"* → `get_doc("JSONScript")` then read the relevant section

## License

MIT — see [LICENSE](./LICENSE).
