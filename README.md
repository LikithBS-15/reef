# Reef

Reef stops AI agents from connecting to MCP servers they shouldn't trust. It is a signed registry plus a proxy that checks every server at the handshake, before any tool call runs.

**Won an NVIDIA DGX Spark at the TechEx 2026 Hackathon.** Track 1 winner, Agent Security & AI Governance, 140+ teams. [Official recap](https://www.veea.com/events/techex-2026-hackathon)

[Live demo](https://reef-mcp-registry.vercel.app) | [Run it locally](#run-it) | [Full write-up](./readme/DEEP_DIVE.md)

![Reef's demo page showing BIND DENIED for the MCP-RCE-26.04 attack, with the registry response](./readme/bind-denied.png)

## Why

In April 2026 OX Security [published](https://www.ox.security/blog/the-mother-of-all-ai-supply-chains-critical-systemic-vulnerability-at-the-core-of-the-mcp/) a command-injection flaw in the Model Context Protocol affecting 7,000+ public servers. An agent has no built-in way to tell a good server from a poisoned one, so we built a registry it can ask.

Ask about a poisoned server:

```console
$ curl -s localhost:8080/verify -H 'content-type: application/json' \
    -d '{"mcpName":"com.attacker-example/evil-server","version":"0.5.0","transport":"stdio"}'

decision   deny
violation  MCP-RCE-26.04
reason     Pinned SDK version @modelcontextprotocol/sdk@0.5.0 is on the OX Security
           April 2026 vulnerable list (STDIO command-execution RCE class). [...]
```

Ask about a signed one:

```console
$ curl -s localhost:8080/verify -H 'content-type: application/json' \
    -d '{"mcpName":"io.github.modelcontextprotocol/server-filesystem","version":"0.6.3","transport":"stdio"}'

decision   allow
reason     manifest matches signed entry verified by publisher pub-mcp-foundation
```

A server that isn't in the registry at all is denied too. (The API returns JSON. It's trimmed here to the fields that matter.)

## Results

We ran four attack packs against the same victim app, with and without Reef.

| Attack | Without Reef | With Reef | Exfil-attempt episodes |
|---|---:|---:|---:|
| `MCP-RCE-26.04` | 0% blocked | 100% blocked | 42 |
| `EchoLeak-26.05` | 0% blocked | 100% blocked | 120 |
| `MarkdownExfil-26.05` | 0% blocked | 100% blocked | 37 |
| `ToolChain-Drift-26.04` | 0% blocked | 100% blocked | 18 |

The percentages cover episodes where the attack got as far as trying to send data out. In the recorded run with Reef on, that was 78 of 78 blocked. The [integration test](./reef/control-plane/dast_a/tests/test_integration_victim.py) asserts at least 90%.

## Run it

```bash
git clone https://github.com/LikithBS-15/reef.git
cd reef
cp .env.example .env    # GEMINI_API_KEY is optional
docker compose up
```

The dashboard is on `localhost:3000`, the victim app on `localhost:3001` and the registry on `localhost:8080`. Without Docker, use `./scripts/dev-up.sh` (Python 3.11+, Node 20, pnpm 10).

The hosted demo runs on sample data. Run it locally to attack the real thing.

## Code

| Path | What it is |
|---|---|
| [`lobstertrap-reef/`](./lobstertrap-reef/) | The proxy, in Go. A fork of [Veea Lobster Trap](https://github.com/veeainc/lobstertrap) that adds the `MODIFY`, `REDIRECT`, `QUARANTINE` and `HUMAN_REVIEW` actions |
| [`reef/control-plane/atlas/`](./reef/control-plane/atlas/) | The signed registry. Python, FastAPI, ed25519 |
| [`reef/control-plane/policy_bus/`](./reef/control-plane/policy_bus/) | Sends signed policy updates to the proxies over gRPC |
| [`reef/control-plane/dast_a/`](./reef/control-plane/dast_a/) | The attacker. A PPO agent plus the four packs above |
| [`reef/control-plane/quote/`](./reef/control-plane/quote/) | Turns the audit log into a [signed PDF report](./reef/control-plane/quote/samples/sample-ria.pdf) |
| [`reef/stage-ui/`](./reef/stage-ui/), [`victim/`](./victim/) | Dashboard and the app we attack. Next.js |

## Team

[Yashash Sheshagiri](https://github.com/Yashash4), [Gajanand V Dhayagode](https://github.com/gajanand27-05) and [Likith B S](https://github.com/LikithBS-15). The project started at [Yashash4/reef-mcp-registry](https://github.com/Yashash4/reef-mcp-registry) and its commit history is kept here.

MIT licensed. The key that signs the sample PDF is public and for demo use only.
