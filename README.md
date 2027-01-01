# Reef

**Reef stops AI agents from connecting to tools they shouldn't trust.**

<table>
<tr><td align="center" width="2000">
<br>
<h1>Won an NVIDIA DGX Spark</h1>
<h3>Winner, Track 1, TechEx 2026 Hackathon</h3>
<p>Agent Security &amp; AI Governance, 140+ teams in the track<br><a href="https://www.veea.com/events/techex-2026-hackathon">Read the official recap</a></p>
</td></tr>
</table>

[Live demo](https://reef-mcp-registry.vercel.app) | [See it block an attack](#see-it-block-an-attack) | [How it works](#how-it-works) | [Original hackathon README](./readme/DEEP_DIVE.md)

## The problem

AI agents don't do much alone. To read your files, search your email or query a database, they plug into small programs called **MCP servers**. Anyone can publish one.

When an agent connects, it has no built-in way to check who made the server or whether someone has changed it. If the server is malicious, the agent hands it your data, or runs its commands.

This is a real problem. In April 2026, OX Security [showed](https://www.ox.security/blog/the-mother-of-all-ai-supply-chains-critical-systemic-vulnerability-at-the-core-of-the-mcp/) that a flaw in how MCP starts servers could let attackers run commands on the host, and counted more than 7,000 exposed public servers.

## What Reef does

Think of the lock icon in your browser. Before you trust a website, the browser checks its certificate. Reef does a similar check for AI agents and the servers they connect to.

Reef sits between the two. When an agent tries to connect, Reef looks the server up in a signed registry and gives one of three answers:

| Answer | When | What happens |
|---|---|---|
| **allow** | The server is registered, the signature is valid and nothing has changed | The agent connects |
| **review** | The server is on hold | A person has to decide |
| **deny** | The server is unknown, altered or known to be dangerous | The connection never opens |

## See it block an attack

**[Open the live demo](https://reef-mcp-registry.vercel.app)**, scroll to *Reef blocks the bind at handshake* and press **Run MCP Block Demo**. Nothing to install. You'll see this:

![Reef's demo page showing BIND DENIED for the attack MCP-RCE-26.04, with the registry's response underneath](./readme/bind-denied.png)

The live demo replays sample data. To get real decisions from Reef, run it on your own computer:

<details>
<summary><b>Run the registry yourself (Git and Python, about two minutes)</b></summary>

<br>

You need Git and Python 3.11 or newer. This runs only the registry, the part that makes the decision.

```bash
git clone https://github.com/LikithBS-15/reef.git
cd reef/reef/control-plane/atlas
pip install .
atlas
```

Keep that running. On the same computer, open `localhost:8080/docs` in your browser, choose `POST /verify`, click *Try it out* and paste in a poisoned server:

```json
{ "mcpName": "com.attacker-example/evil-server", "version": "0.5.0", "transport": "stdio" }
```

Reef answers (shortened):

```json
{ "decision": "deny", "violations": [{ "code": "MCP-RCE-26.04" }] }
```

Now a good one:

```json
{ "mcpName": "io.github.modelcontextprotocol/server-filesystem", "version": "0.6.3", "transport": "stdio" }
```

```json
{ "decision": "allow", "reason": "manifest matches signed entry verified by publisher pub-mcp-foundation" }
```

Change the version to `9.9.9` and it gets denied, because nobody signed that version.

</details>

<details>
<summary><b>Run the whole system with Docker</b></summary>

<br>

From the top folder of the repo:

```bash
cp .env.example .env    # GEMINI_API_KEY is optional
docker compose up
```

These addresses work only on the computer running it:

| Address | What it is |
|---|---|
| `localhost:3000` | Dashboard |
| `localhost:3001` | A deliberately vulnerable AI assistant to attack |
| `localhost:8080` | Registry |
| `localhost:8082` | Report generator |
| `localhost:8083` | Automated attacker |

The Go proxy is optional: `docker compose --profile proxy up`.

</details>

## How it works

```mermaid
flowchart LR
    A["AI agent"] -->|"wants to connect"| P["Reef proxy"]
    P -->|"is this server safe?"| R["Signed registry"]
    R -->|"allow, review or deny"| P
    P -->|"only if allowed"| M["MCP server"]
    P -.->|"every decision"| L["Audit log"]
```

The registry runs six checks. Failing any one of them means **deny**.

| Check | Question it answers |
|---|---|
| Publisher | Did a known publisher sign this? |
| Exact version | Is this the version that was signed? |
| SDK version | Is it built on an SDK with the known flaw? |
| Program fingerprint | Is the program that starts the one that was signed? |
| Connection type | If it starts a program on your machine, is that program's fingerprint on file? |
| Tools | Is it offering only the tools it declared? |

If the registry is down, slow or returns nonsense, the answer is also **deny**. Reef never lets a server through because something broke.

### It also watches the conversation

A trusted server can still pass along a malicious message, such as an email with hidden instructions telling the agent to leak a secret. The proxy reads the traffic and can strip the dangerous part, send the request somewhere safer, hold the conversation, or ask a person.

## Does it work?

Each attack has a test that runs it through the proxy code:

| Attack | What Reef does | Test |
|---|---|---|
| Connect to a known poisoned server | Denied with code `MCP-RCE-26.04` | [mcp_bind_integration_test.go](./lobstertrap-reef/internal/pipeline/mcp_bind_integration_test.go) |
| Connect to a server nobody signed | Denied | [mcp_bind_integration_test.go](./lobstertrap-reef/internal/pipeline/mcp_bind_integration_test.go) |
| Leak a secret through a hidden image link (the EchoLeak trick, CVE-2025-32711) | Blocked or stripped | [denied_domains_test.go](./lobstertrap-reef/internal/pipeline/denied_domains_test.go), [modify_test.go](./lobstertrap-reef/internal/engine/actions/modify_test.go) |
| Drift towards something harmful over many harmless-looking steps | The risk score adds up across steps until it crosses the review limit | [ewma_integration_test.go](./lobstertrap-reef/internal/pipeline/ewma_integration_test.go) |
| Connect while the registry is offline | Denied | [mcp_bind_integration_test.go](./lobstertrap-reef/internal/pipeline/mcp_bind_integration_test.go) |

Run them yourself with Go 1.22 or newer:

```bash
cd lobstertrap-reef
go test ./...
```

## What it doesn't do

- **A signature is not a code review.** It proves who published a server and that it hasn't changed. It can't prove the publisher is honest.
- **The registry contains demo data.** Its 50 servers are examples, signed with keys made on your machine at first start. They are not signatures from the real publishers.
- **Some checks rely on what gets reported.** The program fingerprint and tool list are compared only when the connecting side sends them.
- **It doesn't yet tie a server to its declared connection types.** A server signed for local use only is still allowed over HTTP.
- **The hosted demo runs on sample data.** To attack the real thing, run it locally.

## Find your way around the code

| Folder | What it does | Built with |
|---|---|---|
| [`reef/control-plane/atlas`](./reef/control-plane/atlas/) | The signed registry. **Start here** | Python, FastAPI, ed25519 |
| [`lobstertrap-reef`](./lobstertrap-reef/) | The proxy, built on [Veea Lobster Trap](https://github.com/veeainc/lobstertrap) | Go |
| [`reef/control-plane/policy_bus`](./reef/control-plane/policy_bus/) | Sends signed rule updates to many proxies | Python, gRPC |
| [`reef/control-plane/dast_a`](./reef/control-plane/dast_a/) | An automated attacker that looks for ways around the rules | Python, reinforcement learning |
| [`reef/control-plane/quote`](./reef/control-plane/quote/) | Turns the audit log into a [signed PDF report](./reef/control-plane/quote/samples/sample-ria.pdf). The sample's key is public and for demo use only | Python |
| [`reef/stage-ui`](./reef/stage-ui/), [`victim`](./victim/) | The dashboard and the vulnerable assistant | Next.js |

## Team

- [Likith B S](https://github.com/LikithBS-15)
- [Yashash Sheshagiri](https://github.com/Yashash4)
- [Gajanand V Dhayagode](https://github.com/gajanand27-05)
