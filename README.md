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
      "command": "regai-mcp"
    }
  }
}
```

## License

MIT
