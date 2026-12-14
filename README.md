# regai-mcp

MCP (Model Context Protocol) server exposing three regulated-AI tools in one place:
- `figcheck_verify`: catch made-up numbers in RAG answers ([figcheck](https://github.com/brijeshd16/figcheck))
- `pkgqual_assess`: qualify Python packages for GxP / regulated use ([pkgqual](https://github.com/brijeshd16/pkgqual))
- `releaseproof_collect`: generate signable compliance evidence packs ([releaseproof](https://github.com/brijeshd16/releaseproof))

## Use in Claude Code / Cursor / Windsurf

Add to your MCP config (`~/.claude.json`, `.cursor/mcp.json`, or `mcp_config.json`):

```json
{
  "mcpServers": {
    "regai": {
      "command": "uvx",
      "args": ["regai-mcp"]
    }
  }
}
```

Or install with `pip install regai-mcp` and set `"command": "regai-mcp"`.

## Regulated AI toolkit

Full hub and live demos: [brijeshd16.com/toolkit](https://brijeshd16.com/toolkit)

- [pkgqual](https://brijeshd16.com/pkgqual): qualify Python packages for GxP / regulated use
- [figcheck](https://github.com/brijeshd16/figcheck): catch made-up numbers in RAG answers
- [releaseproof](https://brijeshd16.com/releaseproof): bundle git history, `pkgqual`, and `figcheck` into a signable release evidence pack
- [regai-mcp](https://github.com/brijeshd16/regai-mcp): MCP server exposing all three tools to Claude Code, Cursor, and Windsurf
- [regulated-rag-blueprint](https://github.com/brijeshd16/regulated-rag-blueprint): starter FastAPI + RAG repo wiring all four together in CI

## License

MIT
