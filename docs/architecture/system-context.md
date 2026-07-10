# Agent MCP System Context

Agent MCP is the public marketplace aggregator for independently versioned MCP
servers. It publishes discovery and launch metadata; server implementation and
runtime behavior remain in each server's own repository and package.

```mermaid
flowchart LR
    workloads["Claude Code and agent workloads"]
    marketplace["Marketplace manifest<br/>marketplace.json"]
    plugin["Plugin manifest<br/>plugin.json"]
    catalog["Pinned server catalog<br/>mcp-servers.json"]
    uvx["uvx package launcher"]
    repos["Versioned public server repositories"]
    processes["MCP server processes"]
    systems["Reddit, queues, memory, telemetry, DNS"]
    internal["Internal MCP marketplace<br/>separate private repository"]

    workloads --> marketplace
    marketplace --> plugin
    plugin --> catalog
    catalog --> uvx
    uvx --> repos
    repos --> processes
    processes --> systems
    internal -. not distributed here .-> workloads
```

## Boundaries

- This repository owns the public marketplace, plugin metadata, and
  semver-pinned launch catalog.
- Each referenced repository owns its package, tests, releases, tools, and
  external-system contract.
- `uvx` resolves the pinned package and starts the MCP process in the consumer
  environment; this repository does not host or proxy runtime traffic.
- Proprietary servers and private distribution metadata remain in
  `internal-agent-mcp` and are not referenced from this public marketplace.
