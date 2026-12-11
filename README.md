# SignalNodes MCP Toolkit

**Client Toolkit, 4-Node Configs & n8n Workflow for SignalNodes Hosted Apify MCP Actors (`v1.2.0`)**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](pyproject.toml)
[![CI](https://github.com/Wlegend369/signalnodes-mcp-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/Wlegend369/signalnodes-mcp-toolkit/actions/workflows/ci.yml)

> **Free `$5/mo` Apify credit = 333–500 free runs · `$0.00` actor start fee · Pure Pay-Per-Event (`$0.015` on A1/A3/A4, `$0.01` on A2) + Bronze (-5%) / Silver (-10%) / Gold (-20%) discounts**

Zero-dependency client configurations, an importable n8n dual compliance & AI search readiness workflow, a pure-stdlib Python CLI with local pre-flight validation, and sanitized live-schema sample outputs for all **4 [SignalNodes](https://apify.com/signalnodes)** strictly read-only, **Pure Pay-Per-Event (PPE)** **Apify MCP Actors** hosted via `https://mcp.apify.com`.

> **Client Toolkit Scope:** This open-source repository is a client integration kit—not a self-hosted JSON-RPC MCP server. The remote MCP runtime is hosted by Apify at `https://mcp.apify.com` and requires `Authorization: Bearer ${APIFY_TOKEN}` (zero third-party upstream API keys required).

---

## SignalNodes 4-Node Read-Only MCP Suite

Explore all four live Actors on the **[SignalNodes Apify Publisher Profile](https://apify.com/signalnodes)**:

| Node | Actor Slug & Store Link | Core Capabilities | Pure PPE Price *(Platform Usage Included)* | Store Tier Discounts *(Bronze / Silver / Gold)* | Public 1-Click Task |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **A1** | [`signalnodes/ecommerce-store-audit-mcp`](https://apify.com/signalnodes/ecommerce-store-audit-mcp) | **Shopify Store & Product Feed Audit (Google Shopping) + AI Search Readiness** (`0.1.4`): `robots.txt`, `sitemap.xml`, JSON-LD `Product`/`Offer` & GTIN/SKU hygiene, broken pages/images, Shopify `compare_at_price <= price` inversions, `0–100` severity score, plus free `llms_txt_present` & `ai_crawlers_allowed` GEO signals | **`$0.015`** / `store-audit`<br>*(`$15.00/1k`, `$0.00` start fee)* | `-5%` `$14.25/1k`<br>`-10%` `$13.50/1k`<br>`-20%` `$12.00/1k` | [Try A1 Task](https://apify.com/signalnodes/ecommerce-store-audit-mcp/examples/ecommerce-store-audit-mcp-task) |
| **A2** | [`signalnodes/prediction-markets-intel-mcp`](https://apify.com/signalnodes/prediction-markets-intel-mcp) | **Unified Polymarket & Kalshi Read-Only Intelligence** (`0.1.4`): live market search (empty query returns top-volume markets), properly sorted L2 CLOB orderbook depth & buy-YES VWAP slippage simulation (`clobAssetId`, backward-compatible with `tokenId`), fee-adjusted cross-venue arbitrage spreads | **`$0.01`** / `market-intel`<br>*(`$10.00/1k`, `$0.00` start fee)* | `-5%` `$9.50/1k`<br>`-10%` `$9.00/1k`<br>`-20%` `$8.00/1k` | [Try A2 Task](https://apify.com/signalnodes/prediction-markets-intel-mcp/examples/prediction-markets-intel-mcp-task) |
| **A3** | [`signalnodes/domain-security-deliverability-mcp`](https://apify.com/signalnodes/domain-security-deliverability-mcp) | **10-Dimension Domain Security, Email Deliverability & AI Search Readiness** (`0.1.4`): recursive RFC 7208 SPF 10-lookup cliff detection, DMARC, DKIM, MX/ESP, MTA-STS, TLS-RPT, BIMI, DNSSEC/CAA, native TLS 1.3/X.509, 6 OWASP headers, `security.txt`, RDAP, plus free `llms_txt_present` & `ai_crawlers_allowed` GEO signals | **`$0.015`** / `domain-audit`<br>*(`$15.00/1k`, `$0.00` start fee)* | `-5%` `$14.25/1k`<br>`-10%` `$13.50/1k`<br>`-20%` `$12.00/1k` | [Try A3 Task](https://apify.com/signalnodes/domain-security-deliverability-mcp/examples/domain-security-deliverability-mcp-task) |
| **A4** | [`signalnodes/b2b-company-signals-radar-mcp`](https://apify.com/signalnodes/b2b-company-signals-radar-mcp) | **B2B Company Signals & ATS Hiring Radar (Greenhouse/Lever/Ashby)** (`0.1.1`): live zero-key ATS hiring boards (`open_roles_count`, `departments_breakdown`, `engineering_hiring_ratio`, `hiring_velocity_signal`), evidence-backed HTTP + DoH tech stack, Statuspage/Stripe `/current` live incidents, `security.txt` & Trust Center cues, plus free `llms_txt_present` & `ai_crawlers_allowed` GEO signals | **`$0.015`** / `company-signal`<br>*(`$15.00/1k`, `$0.00` start fee)* | `-5%` `$14.25/1k`<br>`-10%` `$13.50/1k`<br>`-20%` `$12.00/1k` | [Try A4 Task](https://apify.com/signalnodes/b2b-company-signals-radar-mcp/examples/b2b-company-signals-ats-hiring-quick-audit-stripe) |

---

## What's New in `v1.2.0`

1. **New Node A4 — B2B Company Signals & ATS Hiring Radar MCP (`signalnodes/b2b-company-signals-radar-mcp`, Build `0.1.1`):**
   - Strictly read-only, zero-API-key 5-track enrichment engine covering live **Greenhouse / Lever / Ashby** ATS boards, evidence-backed **HTTP + DoH tech stack**, **Statuspage / Stripe `/current`** live incidents, **RFC 9116 `security.txt` & Trust Center** signals, and **AI Search Readiness (`llms_txt_present` & `ai_crawlers_allowed`)**.
   - Includes a verified 1-click public preset Task (`stripe.com`), local offline validator (`--validate a4`), sanitized sample output (`examples/a4-b2b-company-signals.json`), and unified 4-node MCP endpoint configs across all 5 clients.
2. **A1 & A3 Pure PPE Price Cut to `$0.015` (`$15.00/1k`, Effective Immediately):**
   - Lowered A1 (`store-audit`) and A3 (`domain-audit`) from `$0.02` to **`$0.015`** (`$15.00/1k`) to match A4 (`company-signal`), with A2 (`market-intel`) at **`$0.01`** (`$10.00/1k`).
   - All four Actors keep **$0.00 Actor start fee**, platform usage included (`User pays platform usage costs: No`), and automatic Store tier discounts (**Bronze -5% / Silver -10% / Gold -20%**).
3. **A1 / A2 / A3 Build `0.1.4` Polish & Unified 4-Node Discovery:**
   - Streamlined README structures, updated cross-node recommendations across all four Store pages, and unified the 4-node remote MCP URL (`?tools=signalnodes/ecommerce-store-audit-mcp,signalnodes/prediction-markets-intel-mcp,signalnodes/domain-security-deliverability-mcp,signalnodes/b2b-company-signals-radar-mcp`).

---

## Zero Startup Fee & `apify-mcp-server#1266` Zero-Charge Guardrails

Every SignalNodes Actor is engineered for autonomous AI agents without surprise bills:

1. **Pure PPE & Zero Actor-Start Fee (`$0.00`):** Platform usage is included and `apify-actor-start` is disabled on A1, A2, A3, and A4. You never pay compute overhead or container-start charges.
2. **Hardened Against `apify-mcp-server#1266` Schema-Stripping:** Because some MCP adapters strip JSON Schema validation keywords (`additionalProperties`, `minimum`, `maximum`, `uniqueItems`), all hard bounds and SSRF restrictions are enforced both in natural-language schema descriptions and in strict server-side validation—plus mirrored locally in `src/signalnodes_cli.py --validate`.
3. **Zero Charge on Invalid Inputs (`VALIDATION_ERROR` -> `$0.00`):** Unknown keys, booleans passed as integers, out-of-range bounds, conflicting `clobAssetId`/`tokenId` values, all-disabled A4 `include*` tracks, path traversal tokens (`../`), private/loopback/cloud-metadata SSRF targets (`127.0.0.1`, `169.254.169.254`), and duplicate normalized domains abort immediately with `charged_events: 0` and zero outbound requests.
4. **Zero Charge on Blocked or Unreachable Targets:** WAF/robots-blocked storefronts (`A1`), full upstream venue outages (`A2`), `NXDOMAIN`/unreachable domains (`A3`), and zero-signal unreachable company domains (`A4`) emit clean structured records with `charged: false`.

---

## 5-Client 4-Node MCP Quick Setup (`https://mcp.apify.com`)

All ready-to-use templates live in [`configs/`](configs/), point to the unified 4-node endpoint (`A1 + A2 + A3 + A4`), and use `${APIFY_TOKEN}` placeholders (never commit real tokens).

| Client | Template File | Transport |
| :--- | :--- | :--- |
| **Claude Desktop** | [`configs/claude-desktop.json`](configs/claude-desktop.json) | `mcp-remote` -> `https://mcp.apify.com` (4 nodes) |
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

## n8n Dual Compliance & AI Search Readiness Workflow (A1 + A3)

Import [`workflows/n8n-signalnodes-compliance-workflow.json`](workflows/n8n-signalnodes-compliance-workflow.json) directly into n8n (**Workflows -> Import from File**):

1. Pre-filled with verified public demo targets (`https://www.allbirds.com` + `stripe.com`) and an embedded setup Sticky Note ready for n8n community template review (`n8n.io/creators/`).
2. Runs **A1** (`ecommerce-store-audit-mcp`) and **A3** (`domain-security-deliverability-mcp`) in parallel against your storefront URL and root domain.
3. Merges both structured JSON audits, extracts `llms_txt_present` & `ai_crawlers_allowed` GEO signals, and computes a unified alert tier (`CRITICAL` / `HIGH` / `PASS`) catching Shopify/Google Shopping feed defects and RFC 7208 SPF `>10` lookup cliffs in one pass.
4. Routes `CRITICAL`/`HIGH` findings to `ALERT_WEBHOOK_URL` while cleanly logging `PASS` runs.

**Built-in `HTTP Request` vs. Official `@apify/n8n-nodes-apify` Node:**
- The bundled workflow uses standard built-in **`HTTP Request`** nodes calling Apify's public synchronous API (`/run-sync-get-dataset-items`) so it imports with **zero community-package dependencies** on both n8n Cloud and self-hosted instances.
- If you prefer the official verified **`n8n-nodes-apify`** (`@apify/n8n-nodes-apify`) node, you can swap either HTTP Request node for **Apify -> Run Actor** (passing the same JSON body) or **Apify -> Run Task** pointing directly to SignalNodes' public tasks (`ORic25zaTXMWGd13M` for A1 / `jezZ1eciKkWoWqri2` for A3 / `w5ZjVwAJz4AqJk1Ar` for A4).

Required n8n environment variables: `APIFY_TOKEN` (and optional `ALERT_WEBHOOK_URL` for webhook notifications).

---

## Python CLI: Zero-Token `--demo` & BYOK `--run`

Requires **Python 3.10+** with **zero third-party runtime dependencies** (standard library only).

### 1. List all 4 nodes, Pure PPE pricing, discounts & public tasks (offline)

```bash
python -m src.signalnodes_cli --list
```

### 2. Replay sanitized live-schema outputs with zero token (`--demo`)

```bash
python -m src.signalnodes_cli --demo a1
python -m src.signalnodes_cli --demo a2
python -m src.signalnodes_cli --demo a3
python -m src.signalnodes_cli --demo a4
python -m src.signalnodes_cli --demo invalid
```

Sample files are stored in [`examples/`](examples/):
- [`examples/a1-storefront-audit.json`](examples/a1-storefront-audit.json) *(includes `llms_txt_present` & `ai_crawlers_allowed`)*
- [`examples/a2-prediction-markets.json`](examples/a2-prediction-markets.json)
- [`examples/a3-domain-security-audit.json`](examples/a3-domain-security-audit.json) *(includes `llms_txt_present` & `ai_crawlers_allowed`)*
- [`examples/a4-b2b-company-signals.json`](examples/a4-b2b-company-signals.json) *(ATS hiring + tech stack + Statuspage + security/trust + GEO signals)*
- [`examples/zero-charge-validation-error.json`](examples/zero-charge-validation-error.json)

### 3. Local pre-flight input validation (`--validate`)

Catch unknown keys, conflicting aliases, SSRF IPs, invalid ATS slugs, path traversal, or out-of-range integers locally before spending a single cent:

```bash
# Valid A1 payload (exit code 0)
python -m src.signalnodes_cli --validate a1 --input '{"storeUrls":["https://www.allbirds.com"],"mode":"standard"}'

# Valid A2 Polymarket orderbook lookup with clobAssetId (legacy tokenId also accepted)
python -m src.signalnodes_cli --validate a2 --input '{"action":"orderbook_depth","venues":"polymarket","clobAssetId":"1234567890","orderSizeUsd":500}'

# Valid A3 payload (exit code 0)
python -m src.signalnodes_cli --validate a3 --input '{"domains":["stripe.com"],"mode":"standard"}'

# Valid A4 B2B company signals & ATS hiring payload (exit code 0)
python -m src.signalnodes_cli --validate a4 --input '{"domains":["stripe.com","linear.app"],"mode":"standard","maxJobTitles":10}'

# Blocked SSRF metadata IP (exit code 2, charged_events: 0)
python -m src.signalnodes_cli --validate a4 --input '{"domains":["169.254.169.254"]}'
```

### 4. Invoke hosted Apify Actors with your own `APIFY_TOKEN` (`--run`)

`--run` always executes local pre-flight validation first (normalizing legacy `tokenId` to `clobAssetId` for A2), then calls Apify's public synchronous endpoint (`https://api.apify.com/v2/acts/signalnodes~.../run-sync-get-dataset-items`):

```bash
export APIFY_TOKEN="your_apify_token"

python -m src.signalnodes_cli --run a4 \
  --input '{"domains":["stripe.com"],"mode":"standard"}'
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
