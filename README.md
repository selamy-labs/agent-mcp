# agent-mcp

[![CI](https://github.com/selamy-labs/agent-mcp/actions/workflows/quality.yaml/badge.svg)](https://github.com/selamy-labs/agent-mcp/actions/workflows/quality.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

The **public MCP (Model Context Protocol) marketplace-aggregator** for Selamy Labs —
the public counterpart to [`agent-skills`](https://github.com/selamy-labs/agent-skills).
It is the single discovery + distribution point for our public MCP servers. Each
server is **maintained in its own versioned repo** (per-server packaging); this repo
aggregates them, pinned by tag, as a Claude Code plugin marketplace.

Proprietary/internal MCP servers live in the private `internal-agent-mcp` repo.

## Why per-server repos + one aggregator

MCP servers, unlike markdown skills, **are software packages**. Each gets clean,
independent Python packaging, its own CI + coverage gate, its own semver tags, and
`uvx --from git+<repo>@<tag>` reproducible install — without the multi-package
versioning mess of a monorepo. This repo gives them a single home for discovery and
native, pinned distribution, so workloads add **one** marketplace instead of tracking
six repos.

## Servers in the marketplace

Defined in [`mcp-servers.json`](./mcp-servers.json), each pinned to a release revision.
The marketplace currently exposes 7 named configurations backed by 6
independently versioned repositories:

| Server | Repo | Pin | What it does |
|---|---|---|---|
| `laneq` | [selamy-labs/laneq](https://github.com/selamy-labs/laneq) | `v0.4.0` | Local SQLite priority queue for feeding directives to agents |
| `reddit` | [selamy-labs/reddit-mcp](https://github.com/selamy-labs/reddit-mcp) | `v0.1.0` | Terms-aware, read-only Reddit research as typed tools |
| `dispatch` | [selamy-labs/dispatch-mcp](https://github.com/selamy-labs/dispatch-mcp) | `v0.1.0` | Security-constrained dispatch of work to allowlisted lanes |
| `memory` | [selamy-labs/memory-mcp](https://github.com/selamy-labs/memory-mcp) | `v0.1.0` | Read/careful-write over the fleet markdown-memory store |
| `telemetry` | [selamy-labs/telemetry-mcp](https://github.com/selamy-labs/telemetry-mcp) | `537fa00d2ac9f082bacc98af45bff892b49ca9da` | Read-only queries over a configurable metrics backend (BigQuery-ready) |
| `telemetry-emit` | [selamy-labs/telemetry-mcp](https://github.com/selamy-labs/telemetry-mcp) | `v0.2.0` | Write-scoped telemetry event emission for agent and CI instrumentation |
| `dns` | [selamy-labs/dns-mcp](https://github.com/selamy-labs/dns-mcp) | `v0.1.0` | DNS provider operations exposed through typed MCP tools |

## Model

- **Public-first.** A server is public unless it must be private; the privacy
  scanner is the gate. This repo never references internal counterparts.
- **Quality bar.** Each per-server repo carries branch protection + required CI +
  privacy/secret scan + a >=90% coverage floor (matches the public-repo standard).
- **Versioned.** Servers are semver-tagged; the aggregator pins each to a release
  revision for reproducible consumption.
- **Distribution.** This repo is a Claude Code **plugin marketplace** for MCP
  servers (mirroring `agent-skills`), so workloads declare + pin natively rather
  than copying configs around.

## Adding a server

1. Build it in its own repo (`<name>-mcp`), Python-packaged, CI + coverage-gated,
   privacy-clean, semver-tagged. Internal/proprietary servers go in
   `internal-agent-mcp` instead.
2. Add an entry to `mcp-servers.json` pinned to an immutable release revision.
3. CI here validates the manifests + secret-scans before merge.
