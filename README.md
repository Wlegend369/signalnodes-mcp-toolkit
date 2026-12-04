# SignalNodes MCP Toolkit

**Client Toolkit, Configs & n8n Workflow for SignalNodes Hosted Apify MCP Actors**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](pyproject.toml)
[![CI](https://github.com/Wlegend369/signalnodes-mcp-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/Wlegend369/signalnodes-mcp-toolkit/actions/workflows/ci.yml)

Zero-dependency client configurations, an importable n8n compliance workflow, a pure-stdlib Python CLI with local pre-flight validation, and sanitized live-schema sample outputs for the **[SignalNodes](https://apify.com/signalnodes)** family of strictly read-only, Pay-Per-Event (PPE) **Apify MCP Actors** hosted via `https://mcp.apify.com`.

> **Client Toolkit Scope:** This open-source repository is a client integration kit—not a self-hosted JSON-RPC MCP server. The remote MCP runtime is hosted by Apify at `https://mcp.apify.com` and requires `Authorization: Bearer ${APIFY_TOKEN}` (zero third-party upstream API keys required).

---

## SignalNodes Read-Only MCP Suite

Explore all three live Actors on the **[SignalNodes Apify Publisher Profile](https://apify.com/signalnodes)**:

| Node | Actor Slug & Store Link | Core Capabilities | Billing Model & PPE Price | Actor Start Fee |
| :---: | :--- | :--- | :---: | :---: |
| **A1** | [`signalnodes/ecommerce-store-audit-mcp`](https://apify.com/signalnodes/ecommerce-store-audit-mcp) | Read-only Shopify, WooCommerce & generic storefront QA: `robots.txt`, `sitemap.xml`, JSON-LD `Product`/`Offer` & GTIN/SKU hygiene, broken pages/images, Shopify `compare_at_price <= price` inversions, `0–100` severity score | `Pay-per-event + usage`<br>**`$0.02`** / `store-audit` | **$0.00** *(disabled)* |
| **A2** | [`signalnodes/prediction-markets-intel-mcp`](https://apify.com/signalnodes/prediction-markets-intel-mcp) | Unified Polymarket & Kalshi read-only intelligence: live market search, properly sorted L2 CLOB orderbook depth & buy-YES VWAP slippage simulation, fee-adjusted cross-venue arbitrage spreads | `Pay-per-event + usage`<br>**`$0.01`** / `market-intel` | **$0.00** *(disabled)* |
| **A3** | [`signalnodes/domain-security-deliverability-mcp`](https://apify.com/signalnodes/domain-security-deliverability-mcp) | 10-dimension domain security & email deliverability audit: recursive RFC 7208 SPF 10-lookup cliff detection, DMARC, DKIM, MX/ESP, MTA-STS, TLS-RPT, BIMI, DNSSEC/CAA, native TLS 1.3/X.509, 6 OWASP headers, `security.txt`, RDAP | `Pay-per-event + usage`<br>**`$0.02`** / `domain-audit` | **$0.00** *(disabled)* |

---

## Zero Startup Fee & `apify-mcp-server#1266` Zero-Charge Guardrails

Every SignalNodes Actor is engineered for autonomous AI agents without surprise bills:

1. **Zero Actor-Start Fee (`$0.00`):** `apify-actor-start` is disabled on A1, A2, and A3. You never pay just to start a container.
2. **Hardened Against `apify-mcp-server#1266` Schema-Stripping:** Because some MCP adapters strip JSON Schema validation keywords (`additionalProperties`, `minimum`, `maximum`, `uniqueItems`), all hard bounds and SSRF restrictions are enforced both in natural-language schema descriptions and in strict server-side validation—plus mirrored locally in `src/signalnodes_cli.py --validate`.
3. **Zero Charge on Invalid Inputs (`VALIDATION_ERROR` -> `$0.00`):** Unknown keys, booleans passed as integers, out-of-range bounds, path traversal tokens (`../`), private/loopback/cloud-metadata SSRF targets (`127.0.0.1`, `169.254.169.254`), and duplicate normalized domains abort immediately with `charged_events: 0` and zero outbound requests.
4. **Zero Charge on Blocked or Unreachable Targets:** WAF/robots-blocked storefronts (`A1`), full upstream venue outages (`A2`), and `NXDOMAIN`/unreachable domains (`A3`) emit clean structured records with `charged: false`.

---

## 5-Client MCP Quick Setup (`https://mcp.apify.com`)

All ready-to-use templates live in [`configs/`](configs/) and use `${APIFY_TOKEN}` placeholders (never commit real tokens).

| Client | Template File | Transport |
| :--- | :--- | :--- |
| **Claude Desktop** | [`configs/claude-desktop.json`](configs/claude-desktop.json) | `mcp-remote` -> `https://mcp.apify.com` |
| **Cursor** | [`configs/cursor-mcp.json`](configs/cursor-mcp.json) | Remote HTTP (`url` + Bearer header) |
| **VS Code (`.vscode/mcp.json`)** | [`configs/vscode-mcp.json`](configs/vscode-mcp.json) | Remote HTTP (`type: "http"`) |
| **Windsurf** | [`configs/windsurf-mcp.json`](configs/windsurf-mcp.json) | Remote HTTP (`serverUrl` + Bearer header) |
| **Claude Code CLI** | [`configs/claude-code-cli.sh`](configs/claude-code-cli.sh) | `claude mcp add --transport http` |

Generate any JSON configuration directly from the CLI:

```bash
python -m src.signalnodes_cli --gen-config cursor
python -m src.signalnodes_cli --gen-config claude-desktop
python -m src.signalnodes_cli --gen-config vscode
python -m src.signalnodes_cli --gen-config windsurf
```

Or register directly in Claude Code CLI:

```bash
export APIFY_TOKEN="your_apify_token"
bash configs/claude-code-cli.sh
```

---

## n8n Dual Compliance Workflow (A1 + A3)

Import [`workflows/n8n-signalnodes-compliance-workflow.json`](workflows/n8n-signalnodes-compliance-workflow.json) directly into n8n (**Workflows -> Import from File**):

1. Runs **A1** (`ecommerce-store-audit-mcp`) and **A3** (`domain-security-deliverability-mcp`) in parallel against your storefront URL and root domain.
2. Merges both structured JSON audits and computes a unified alert tier (`CRITICAL` / `HIGH` / `PASS`), catching GMC policy defects and RFC 7208 SPF `>10` lookup cliffs in one pass.
3. Routes `CRITICAL`/`HIGH` findings to `ALERT_WEBHOOK_URL` while cleanly logging `PASS` runs.

Required n8n environment variables: `APIFY_TOKEN` (and optional `ALERT_WEBHOOK_URL` for webhook notifications).

---

## Python CLI: Zero-Token `--demo` & BYOK `--run`

Requires **Python 3.10+** with **zero third-party runtime dependencies** (standard library only).

### 1. List all 3 nodes & transparent PPE pricing (offline)

```bash
python -m src.signalnodes_cli --list
```

### 2. Replay sanitized live-schema outputs with zero token (`--demo`)

```bash
python -m src.signalnodes_cli --demo a1
python -m src.signalnodes_cli --demo a2
python -m src.signalnodes_cli --demo a3
python -m src.signalnodes_cli --demo invalid
```

Sample files are stored in [`examples/`](examples/):
- [`examples/a1-storefront-audit.json`](examples/a1-storefront-audit.json)
- [`examples/a2-prediction-markets.json`](examples/a2-prediction-markets.json)
- [`examples/a3-domain-security-audit.json`](examples/a3-domain-security-audit.json)
- [`examples/zero-charge-validation-error.json`](examples/zero-charge-validation-error.json)

### 3. Local pre-flight input validation (`--validate`)

Catch unknown keys, SSRF IPs, path traversal, or out-of-range integers locally before spending a single cent:

```bash
# Valid A3 payload (exit code 0)
python -m src.signalnodes_cli --validate a3 --input '{"domains":["stripe.com"],"mode":"standard"}'

# Blocked SSRF metadata IP (exit code 2, charged_events: 0)
python -m src.signalnodes_cli --validate a3 --input '{"domains":["169.254.169.254"]}'
```

### 4. Invoke hosted Apify Actors with your own `APIFY_TOKEN` (`--run`)

`--run` always executes local pre-flight validation first, then calls Apify's public synchronous endpoint (`https://api.apify.com/v2/acts/signalnodes~.../run-sync-get-dataset-items`):

```bash
export APIFY_TOKEN="your_apify_token"

python -m src.signalnodes_cli --run a2 \
  --input '{"action":"search_markets","venues":"all","query":"Fed rate cut","limit":5}'
```

Optional editable install for the `signalnodes-mcp` console command:

```bash
pip install -e .
signalnodes-mcp --list
```

---

## Development & Offline Test Suite

All unit tests run 100% offline with mocked HTTP calls and strict JSON/asset validation:

```bash
python -X utf8 -B -m pytest -v -p no:cacheprovider
```

---

## License

Released under the [MIT License](LICENSE) (`Copyright (c) 2026 SignalNodes`).
