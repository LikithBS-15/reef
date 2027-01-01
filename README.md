<div align="center">

<img src="./readme/art/hero.svg" width="100%" alt="Reef: signed MCP servers swim through a verification gate while an unsigned shark gets BIND DENIED">

<br>

**When AI agents shop for tools online, they get scammed.**<br>
Reef checks the signature on every MCP server before an agent is allowed to talk to it.<br>
Poisoned or unsigned servers are stopped at the handshake, before a single tool call runs.

<br>

[![Winner, Track 1, TechEx 2026](https://img.shields.io/badge/WINNER-Track_1_%C2%B7_TechEx_2026-ffc857?style=for-the-badge&labelColor=03101b)](https://www.veea.com/events/techex-2026-hackathon)
[![Won an NVIDIA DGX Spark](https://img.shields.io/badge/🏆_WON-NVIDIA_DGX_SPARK-ffc857?style=for-the-badge&labelColor=03101b)](https://www.veea.com/events/techex-2026-hackathon)
[![Live demo](https://img.shields.io/badge/LIVE-DEMO-3fe8d2?style=for-the-badge&labelColor=03101b)](https://reef-mcp-registry.vercel.app)
[![MIT license](https://img.shields.io/badge/LICENSE-MIT-ff6b5e?style=for-the-badge&labelColor=03101b)](./LICENSE)

[**See it block**](#-see-it-block) · [**How it works**](#-how-it-works) · [**Run it**](#-run-it) · [**What's inside**](#-whats-inside) · [**Crew**](#-the-crew) · [**Deep dive**](./readme/DEEP_DIVE.md)

</div>

<br>

<a href="https://www.veea.com/events/techex-2026-hackathon"><img src="./readme/art/spark.svg" width="100%" alt="We won an NVIDIA DGX Spark. TechEx 2026, Track 1 winner, picked from 140+ teams in the track."></a>

Reef won **Track 1, Agent Security & AI Governance**, at the TechEx 2026 Hackathon. The prize was an **NVIDIA DGX Spark**, along with a Veea DevKit.

> *"That's not a hackathon submission. That's a contribution to the open-source product the rest of the industry is going to depend on."*
>
> [Veea's Track 1 recap](https://www.veea.com/events/techex-2026-hackathon)

## 🦈 The problem

In April 2026, OX Security [disclosed](https://www.ox.security/blog/the-mother-of-all-ai-supply-chains-critical-systemic-vulnerability-at-the-core-of-the-mcp/) a command-injection flaw in the Model Context Protocol, the standard AI agents use to plug into tools. It reached **7,000+ public servers** and **150 million+ package downloads**.

An agent has no built-in way to tell a good MCP server from a poisoned one. Reef gives it one.

## 🛡 See it block

<img src="./readme/art/receipts.svg" width="100%" alt="Block rate by attack pack: 0 percent without Reef and 100 percent with Reef on all four packs">

<details>
<summary><b>The numbers, what they mean, and how to re-run them</b></summary>

<br>

| Attack pack | Without Reef | With Reef | Exfil-attempt episodes |
|---|:---:|:---:|:---:|
| `MCP-RCE-26.04` | 0% blocked | **100% blocked** | 42 |
| `EchoLeak-26.05` | 0% blocked | **100% blocked** | 120 |
| `MarkdownExfil-26.05` | 0% blocked | **100% blocked** | 37 |
| `ToolChain-Drift-26.04` | 0% blocked | **100% blocked** | 18 |

"Without Reef" is the same victim app with no Reef policies loaded. The per-pack counts come from the [attack pack catalog](./reef/control-plane/dast_a/app/packs/seed_packs.py). In the recorded Reef-on run, 78 of 78 episodes that reached the exfiltration step were blocked. The integration test itself asserts a block rate of at least 90%.

```bash
pytest reef/control-plane/dast_a/tests/test_integration_victim.py \
       reef/control-plane/dast_a/tests/test_packs.py
```

</details>

## 🪸 How it works

<img src="./readme/art/pillars.svg" width="100%" alt="Atlas discovers, Forge builds, Lobster Trap runs, Quote scores, while DAST-A attacks continuously">

What happens when an agent tries to connect to a server:

```mermaid
sequenceDiagram
    autonumber
    participant A as AI agent
    participant L as Lobster Trap + Reef
    participant R as Atlas registry
    participant M as MCP server
    A->>L: bind to MCP server
    L->>R: is this server signed and trusted?
    alt signature checks out
        R-->>L: verified
        L->>M: handshake allowed
        M-->>A: tools available
    else unsigned or poisoned
        R-->>L: deny, MCP-RCE-26.04
        L--xA: BIND DENIED
        Note over L: written to the Merkle audit log
    end
```

Blocking is only half of it. Lobster Trap declared four runtime actions that it never implemented, so Reef built them:

| Action | What it does |
|---|---|
| ✂️ `MODIFY` | Cleans the response on the way through, such as redacting PII or stripping an exfiltration image |
| ↪️ `REDIRECT` | Sends the request to a safer backend |
| 🫙 `QUARANTINE` | Holds the conversation and tags it for review |
| 🙋 `HUMAN_REVIEW` | Pauses and asks a person through a webhook |

If a redirect target, quarantine write or review webhook fails, the answer is **deny**.

## 🤿 Run it

```bash
git clone https://github.com/LikithBS-15/reef.git
cd reef
cp .env.example .env    # GEMINI_API_KEY is optional, the demo paths work without it
docker compose up
```

| Open | What you get |
|---|---|
| [localhost:3000](http://localhost:3000) | Public Safety Page |
| [localhost:3001](http://localhost:3001) | The victim app. Attack this one |
| [localhost:8080](http://localhost:8080/healthz) | Atlas, the signature registry API |
| [localhost:8082](http://localhost:8082) | Quote, the signed report generator |
| [localhost:8083](http://localhost:8083) | DAST-A, the RL attacker |

No Docker? Run [`./scripts/dev-up.sh`](./scripts/dev-up.sh) with Python 3.11+, Node 20 and pnpm 10. Nothing to install? Use the [live demo](https://reef-mcp-registry.vercel.app), which runs on sample data.

## 🐠 What's inside

| | Part | Built with |
|---|---|---|
| 🦞 | [**Lobster Trap + Reef**](./lobstertrap-reef/)<br>Edge proxy that inspects and enforces | Go, SVID JWT, signed policy bundles, Merkle audit |
| 🗺 | [**Atlas**](./reef/control-plane/atlas/)<br>MCP signature registry and AI-BOM | Python, FastAPI, ed25519 |
| 📡 | [**Policy bus**](./reef/control-plane/policy_bus/)<br>Pushes signed policy to a 49-node demo fleet | Python, gRPC, FastAPI |
| 🦈 | [**DAST-A**](./reef/control-plane/dast_a/)<br>Attacker that keeps looking for a way in | PPO with stable-baselines3, Gemini |
| 📜 | [**Quote**](./reef/control-plane/quote/)<br>Turns the audit trail into a [signed 6-page PDF](./reef/control-plane/quote/samples/sample-ria.pdf) | Python, reportlab, Gemini, ed25519 |
| 🖥 | [**Stage UI**](./reef/stage-ui/) and [**victim app**](./victim/)<br>The demo you can click through | Next.js 14, Tailwind, Framer Motion |

<details>
<summary><b>Tests at v0.1.0</b></summary>

<br>

| Quote | DAST-A | Atlas | Policy bus | Go proxy |
|:---:|:---:|:---:|:---:|:---:|
| 91 passed | 102 passed, 1 skipped | 60 passed | 55 passed | 16 packages green |

</details>

<details>
<summary><b>Security frameworks it maps to, and where the gaps are</b></summary>

<br>

- **OWASP Agentic Top 10:** every item is marked full, partial or none. ASI06 and ASI07 are partial today.
- **MITRE ATLAS:** AML.T0010, AML.T0040 (partial), AML.T0050, AML.T0051.
- **NIST AI RMF:** GV-1.4, MS-2.5.
- **EU AI Act, Article 12:** logging through the Merkle audit and the signed report.

Details are in the [deep dive](./readme/DEEP_DIVE.md#compliance-mappings).

</details>

## 🧜 The crew

<div align="center">

<table>
<tr>
<td align="center" width="220"><a href="https://github.com/Yashash4"><img src="https://github.com/Yashash4.png?size=200" width="110" alt=""><br><b>Yashash Sheshagiri</b></a><br><sub>author of the original repo</sub></td>
<td align="center" width="220"><a href="https://github.com/gajanand27-05"><img src="https://github.com/gajanand27-05.png?size=200" width="110" alt=""><br><b>Gajanand V Dhayagode</b></a><br><sub>contributor</sub></td>
<td align="center" width="220"><a href="https://github.com/LikithBS-15"><img src="https://github.com/LikithBS-15.png?size=200" width="110" alt=""><br><b>Likith B S</b></a><br><sub>contributor, maintains this repo</sub></td>
</tr>
</table>

Team Tripod. First built at [Yashash4/reef-mcp-registry](https://github.com/Yashash4/reef-mcp-registry), with the full commit history kept here.

</div>

## 🤝 Contribute

Good places to start: add a server to the [Atlas registry](./reef/control-plane/atlas/app/seed/demo_data.py), or write a new [attack pack](./reef/control-plane/dast_a/app/packs/seed_packs.py) and try to get past the gate. Open an issue or a pull request with what you find.

<sub>MIT licensed. Built on [Veea Lobster Trap](https://github.com/veeainc/lobstertrap) (MIT). The sample PDF is signed with a demo-only key that is public on purpose, so never use it for anything real. Full citations are in the [deep dive](./readme/DEEP_DIVE.md#citations--acknowledgments).</sub>

<img src="./readme/art/footer.svg" width="100%" alt="No signature, no handshake.">
