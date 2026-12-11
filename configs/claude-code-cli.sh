#!/usr/bin/env bash
set -euo pipefail

# Register all 4 SignalNodes read-only Pay-Per-Event MCP Actors in Claude Code CLI.
# Usage:
#   export APIFY_TOKEN="your_apify_token"
#   bash configs/claude-code-cli.sh

if [[ -z "${APIFY_TOKEN:-}" ]]; then
  echo "Error: APIFY_TOKEN environment variable is not set." >&2
  echo "Run: export APIFY_TOKEN=\"<your-apify-token>\" && bash configs/claude-code-cli.sh" >&2
  exit 1
fi

MCP_URL="https://mcp.apify.com/?tools=signalnodes/ecommerce-store-audit-mcp,signalnodes/prediction-markets-intel-mcp,signalnodes/domain-security-deliverability-mcp,signalnodes/b2b-company-signals-radar-mcp"

claude mcp add \
  --transport http \
  signalnodes \
  "${MCP_URL}" \
  --header "Authorization: Bearer ${APIFY_TOKEN}"

echo "Registered 'signalnodes' MCP server (A1 + A2 + A3 + A4) in Claude Code."
