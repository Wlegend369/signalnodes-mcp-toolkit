import sys; sys.dont_write_bytecode = True

import argparse
import ipaddress
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = REPO_ROOT / "examples"
CONFIGS_DIR = REPO_ROOT / "configs"

MCP_ENDPOINT_BASE = "https://mcp.apify.com/"
APIFY_ACTS_URL = "https://api.apify.com/v2/acts"
PUBLISHER_URL = "https://apify.com/signalnodes"

CGNAT_NETWORK = ipaddress.ip_network("100.64.0.0/10")

A1_RESERVED_SUFFIXES = (
    ".local",
    ".internal",
    ".lan",
    ".home",
    ".arpa",
    ".localhost",
    ".invalid",
    ".test",
    ".localdomain",
    ".corp",
    ".intranet",
)

A3_RESERVED_SUFFIXES = A1_RESERVED_SUFFIXES + (".example",)

A2_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
A3_SELECTOR_RE = re.compile(r"^[a-z0-9](?:[a-z0-9._-]{0,61}[a-z0-9])?$")
A4_SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9_-]{0,61}[a-z0-9])?$")
RFC1035_LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
OBFUSCATED_INT_IP_RE = re.compile(r"^(?:0x[0-9a-fA-F]+|[0-9]+)$")

NODES: dict[str, dict[str, Any]] = {
    "a1": {
        "id": "a1",
        "name": "Shopify Store & Product Feed Audit (Google Shopping) MCP",
        "actor_slug": "signalnodes/ecommerce-store-audit-mcp",
        "api_actor_id": "signalnodes~ecommerce-store-audit-mcp",
        "store_url": "https://apify.com/signalnodes/ecommerce-store-audit-mcp",
        "public_task_url": "https://apify.com/signalnodes/ecommerce-store-audit-mcp/examples/ecommerce-store-audit-mcp-task",
        "build": "0.1.4",
        "pricing_model": "Pure Pay-Per-Event (platform usage included)",
        "platform_usage_included": True,
        "actor_start_fee_usd": 0.0,
        "ppe_event": "store-audit",
        "unit_price_usd": 0.015,
        "store_discounts": {
            "bronze": {"discount_pct": 5, "price_per_1k_usd": 14.25},
            "silver": {"discount_pct": 10, "price_per_1k_usd": 13.5},
            "gold": {"discount_pct": 20, "price_per_1k_usd": 12.0},
        },
        "unit_description": "per audited storefront (status='audited')",
        "geo_signals": ["llms_txt_present", "ai_crawlers_allowed"],
        "read_only": True,
        "input_fields": [
            "storeUrls (required, 1..10 public http/https URLs; prefill: ['https://www.allbirds.com'])",
            "mode ('quick' | 'standard', default 'standard')",
            "maxProductSamples (int 1..10, default 3)",
            "maxImageSamples (int 0..15, default 6)",
            "timeoutSec (int 5..45, default 25)",
        ],
    },
    "a2": {
        "id": "a2",
        "name": "Prediction Markets Intelligence MCP (Polymarket & Kalshi)",
        "actor_slug": "signalnodes/prediction-markets-intel-mcp",
        "api_actor_id": "signalnodes~prediction-markets-intel-mcp",
        "store_url": "https://apify.com/signalnodes/prediction-markets-intel-mcp",
        "public_task_url": "https://apify.com/signalnodes/prediction-markets-intel-mcp/examples/prediction-markets-intel-mcp-task",
        "build": "0.1.4",
        "pricing_model": "Pure Pay-Per-Event (platform usage included)",
        "platform_usage_included": True,
        "actor_start_fee_usd": 0.0,
        "ppe_event": "market-intel",
        "unit_price_usd": 0.01,
        "store_discounts": {
            "bronze": {"discount_pct": 5, "price_per_1k_usd": 9.5},
            "silver": {"discount_pct": 10, "price_per_1k_usd": 9.0},
            "gold": {"discount_pct": 20, "price_per_1k_usd": 8.0},
        },
        "unit_description": "per valid market intelligence query",
        "read_only": True,
        "input_fields": [
            "action ('search_markets' | 'orderbook_depth' | 'cross_venue_spread')",
            "venues ('all' | 'polymarket' | 'kalshi')",
            "query (str 0..120; empty string returns top volume markets)",
            "limit (int 1..30, default 10)",
            "minLiquidityUsd (num 0..10000000, default 0)",
            "marketId / clobAssetId (legacy alias: tokenId) / ticker (regex ^[A-Za-z0-9._:-]{1,128}$)",
            "orderSizeUsd (num 1..1000000, default 1000)",
            "minSpreadBps (int 0..5000, default 50)",
            "minMatchScore (num 0.2..1.0, default 0.45)",
            "timeoutSec (int 5..35, default 15)",
        ],
    },
    "a3": {
        "id": "a3",
        "name": "Domain Security & Email Deliverability MCP",
        "actor_slug": "signalnodes/domain-security-deliverability-mcp",
        "api_actor_id": "signalnodes~domain-security-deliverability-mcp",
        "store_url": "https://apify.com/signalnodes/domain-security-deliverability-mcp",
        "public_task_url": "https://apify.com/signalnodes/domain-security-deliverability-mcp/examples/domain-security-deliverability-mcp-task",
        "build": "0.1.4",
        "pricing_model": "Pure Pay-Per-Event (platform usage included)",
        "platform_usage_included": True,
        "actor_start_fee_usd": 0.0,
        "ppe_event": "domain-audit",
        "unit_price_usd": 0.015,
        "store_discounts": {
            "bronze": {"discount_pct": 5, "price_per_1k_usd": 14.25},
            "silver": {"discount_pct": 10, "price_per_1k_usd": 13.5},
            "gold": {"discount_pct": 20, "price_per_1k_usd": 12.0},
        },
        "unit_description": "per audited domain (status='audited')",
        "geo_signals": ["llms_txt_present", "ai_crawlers_allowed"],
        "read_only": True,
        "input_fields": [
            "domains (required, 1..10 unique public domains; prefill: ['stripe.com'])",
            "mode ('quick' | 'standard' | 'deep', default 'standard')",
            "dkimSelectors (0..8 unique DNS selector labels)",
            "includeHttpHeaders (bool, default true)",
            "includeRdap (bool, default true)",
            "timeoutSec (int 5..30, default 15)",
        ],
    },
    "a4": {
        "id": "a4",
        "name": "B2B Company Signals & ATS Hiring Radar MCP (Greenhouse/Lever)",
        "actor_slug": "signalnodes/b2b-company-signals-radar-mcp",
        "api_actor_id": "signalnodes~b2b-company-signals-radar-mcp",
        "store_url": "https://apify.com/signalnodes/b2b-company-signals-radar-mcp",
        "public_task_url": "https://apify.com/signalnodes/b2b-company-signals-radar-mcp/examples/b2b-company-signals-ats-hiring-quick-audit-stripe",
        "build": "0.1.1",
        "pricing_model": "Pure Pay-Per-Event (platform usage included)",
        "platform_usage_included": True,
        "actor_start_fee_usd": 0.0,
        "ppe_event": "company-signal",
        "unit_price_usd": 0.015,
        "store_discounts": {
            "bronze": {"discount_pct": 5, "price_per_1k_usd": 14.25},
            "silver": {"discount_pct": 10, "price_per_1k_usd": 13.5},
            "gold": {"discount_pct": 20, "price_per_1k_usd": 12.0},
        },
        "unit_description": "per audited company domain (status='audited')",
        "geo_signals": ["llms_txt_present", "ai_crawlers_allowed"],
        "read_only": True,
        "input_fields": [
            "domains (required, 1..10 unique public domains or http(s) URLs; prefill: ['stripe.com'])",
            "mode ('quick' | 'standard' | 'deep', default 'standard')",
            "atsBoardSlugs (0..10 unique lowercase Greenhouse/Lever/Ashby slugs)",
            "includeJobs (bool, default true; at least one include* track must be true)",
            "includeTechStack (bool, default true)",
            "includeStatusPage (bool, default true)",
            "includeSecurityGeo (bool, default true)",
            "maxJobTitles (int 1..25, default 10)",
            "timeoutSec (int 5..30, default 15)",
        ],
    },
}

DEMO_FILES: dict[str, str] = {
    "a1": "a1-storefront-audit.json",
    "a2": "a2-prediction-markets.json",
    "a3": "a3-domain-security-audit.json",
    "a4": "a4-b2b-company-signals.json",
    "invalid": "zero-charge-validation-error.json",
}

CONFIG_FILES: dict[str, str] = {
    "claude-desktop": "claude-desktop.json",
    "cursor": "cursor-mcp.json",
    "vscode": "vscode-mcp.json",
    "windsurf": "windsurf-mcp.json",
}


def _is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_strict_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def _is_ip_literal(host: str) -> bool:
    cleaned = host.strip().strip("[]")
    if not cleaned:
        return False
    if OBFUSCATED_INT_IP_RE.match(cleaned):
        return True
    try:
        ipaddress.ip_address(cleaned)
        return True
    except ValueError:
        return False


def _is_non_public_ip(host: str) -> bool:
    cleaned = host.strip().strip("[]")
    if OBFUSCATED_INT_IP_RE.match(cleaned):
        return True
    try:
        ip_obj = ipaddress.ip_address(cleaned)
    except ValueError:
        return False
    if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None:
        ip_obj = ip_obj.ipv4_mapped
    if isinstance(ip_obj, ipaddress.IPv4Address) and ip_obj in CGNAT_NETWORK:
        return True
    return bool(
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def _validate_a1(payload: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    allowed_keys = {
        "storeUrls",
        "mode",
        "maxProductSamples",
        "maxImageSamples",
        "timeoutSec",
    }
    errors: list[str] = []
    unknown = sorted(set(payload.keys()) - allowed_keys)
    if unknown:
        errors.append(f"Unknown key(s) rejected: {', '.join(unknown)}")

    store_urls = payload.get("storeUrls")
    normalized_urls: list[str] = []
    if not isinstance(store_urls, list) or not (1 <= len(store_urls) <= 10):
        errors.append("storeUrls must be a non-empty list of 1 to 10 public http/https URLs")
    else:
        seen: set[str] = set()
        for idx, raw_url in enumerate(store_urls):
            if not isinstance(raw_url, str) or not raw_url.strip():
                errors.append(f"storeUrls[{idx}]: must be a non-empty string")
                continue
            url = raw_url.strip()
            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme not in ("http", "https"):
                errors.append(f"storeUrls[{idx}]: scheme must be http or https")
                continue
            if parsed.username is not None or parsed.password is not None:
                errors.append(f"storeUrls[{idx}]: embedded credentials are forbidden")
                continue
            host = (parsed.hostname or "").strip().lower().rstrip(".")
            if not host:
                errors.append(f"storeUrls[{idx}]: missing hostname")
                continue
            if host == "localhost" or any(host.endswith(suf) for suf in A1_RESERVED_SUFFIXES):
                errors.append(f"storeUrls[{idx}]: restricted or local host rejected ({host})")
                continue
            if _is_non_public_ip(host):
                errors.append(f"storeUrls[{idx}]: non-public or SSRF IP rejected ({host})")
                continue
            if "." not in host and not _is_ip_literal(host):
                errors.append(f"storeUrls[{idx}]: single-label hostname rejected ({host})")
                continue
            dedupe_key = url.rstrip("/").lower()
            if dedupe_key in seen:
                errors.append(f"storeUrls[{idx}]: duplicate URL rejected ({url})")
                continue
            seen.add(dedupe_key)
            normalized_urls.append(url)

    mode = payload.get("mode", "standard")
    if not isinstance(mode, str) or mode not in ("quick", "standard"):
        errors.append("mode must be 'quick' or 'standard'")

    max_products = payload.get("maxProductSamples", 3)
    if not _is_strict_int(max_products) or not (1 <= max_products <= 10):
        errors.append("maxProductSamples must be an integer between 1 and 10 (booleans rejected)")

    max_images = payload.get("maxImageSamples", 6)
    if not _is_strict_int(max_images) or not (0 <= max_images <= 15):
        errors.append("maxImageSamples must be an integer between 0 and 15 (booleans rejected)")

    timeout_sec = payload.get("timeoutSec", 25)
    if not _is_strict_int(timeout_sec) or not (5 <= timeout_sec <= 45):
        errors.append("timeoutSec must be an integer between 5 and 45 (booleans rejected)")

    clean = {
        "storeUrls": normalized_urls,
        "mode": mode,
        "maxProductSamples": max_products,
        "maxImageSamples": max_images,
        "timeoutSec": timeout_sec,
    }
    return errors, clean


def _validate_a2_id(field: str, value: Any, errors: list[str]) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        errors.append(f"{field} must be a string")
        return None
    trimmed = value.strip()
    if trimmed in (".", "..") or ".." in trimmed or not A2_ID_RE.match(trimmed):
        errors.append(
            f"{field} must match ^[A-Za-z0-9._:-]{{1,128}}$ and must not contain path traversal"
        )
        return None
    return trimmed


def _validate_a2(payload: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    allowed_keys = {
        "action",
        "venues",
        "query",
        "limit",
        "minLiquidityUsd",
        "marketId",
        "clobAssetId",
        "tokenId",
        "ticker",
        "orderSizeUsd",
        "minSpreadBps",
        "minMatchScore",
        "timeoutSec",
    }
    errors: list[str] = []
    unknown = sorted(set(payload.keys()) - allowed_keys)
    if unknown:
        errors.append(f"Unknown key(s) rejected: {', '.join(unknown)}")

    action = payload.get("action", "search_markets")
    if not isinstance(action, str) or action not in (
        "search_markets",
        "orderbook_depth",
        "cross_venue_spread",
    ):
        errors.append("action must be 'search_markets', 'orderbook_depth', or 'cross_venue_spread'")

    venues = payload.get("venues", "all")
    if not isinstance(venues, str) or venues not in ("all", "polymarket", "kalshi"):
        errors.append("venues must be 'all', 'polymarket', or 'kalshi'")

    query = payload.get("query", "")
    if not isinstance(query, str) or len(query.strip()) > 120:
        errors.append("query must be a string of 0 to 120 characters")

    limit = payload.get("limit", 10)
    if not _is_strict_int(limit) or not (1 <= limit <= 30):
        errors.append("limit must be an integer between 1 and 30 (booleans rejected)")

    min_liq = payload.get("minLiquidityUsd", 0)
    if not _is_strict_number(min_liq) or not (0 <= float(min_liq) <= 10_000_000):
        errors.append("minLiquidityUsd must be a number between 0 and 10000000")

    market_id = _validate_a2_id("marketId", payload.get("marketId"), errors)
    clob_asset_id = _validate_a2_id("clobAssetId", payload.get("clobAssetId"), errors)
    legacy_token_id = _validate_a2_id("tokenId", payload.get("tokenId"), errors)
    if (
        clob_asset_id is not None
        and legacy_token_id is not None
        and clob_asset_id != legacy_token_id
    ):
        errors.append(
            "Conflicting clobAssetId and legacy tokenId values provided; supply clobAssetId only or matching values"
        )
    effective_clob_asset_id = (
        clob_asset_id if clob_asset_id is not None else legacy_token_id
    )
    ticker = _validate_a2_id("ticker", payload.get("ticker"), errors)

    order_size = payload.get("orderSizeUsd", 1000)
    if not _is_strict_number(order_size) or not (1 <= float(order_size) <= 1_000_000):
        errors.append("orderSizeUsd must be a number between 1 and 1000000")

    min_spread_bps = payload.get("minSpreadBps", 50)
    if not _is_strict_int(min_spread_bps) or not (0 <= min_spread_bps <= 5000):
        errors.append("minSpreadBps must be an integer between 0 and 5000 (booleans rejected)")

    min_match = payload.get("minMatchScore", 0.45)
    if not _is_strict_number(min_match) or not (0.2 <= float(min_match) <= 1.0):
        errors.append("minMatchScore must be a number between 0.2 and 1.0")

    timeout_sec = payload.get("timeoutSec", 15)
    if not _is_strict_int(timeout_sec) or not (5 <= timeout_sec <= 35):
        errors.append("timeoutSec must be an integer between 5 and 35 (booleans rejected)")

    if action == "orderbook_depth":
        if venues not in ("polymarket", "kalshi"):
            errors.append("For action='orderbook_depth', venues must be 'polymarket' or 'kalshi'")
        elif venues == "polymarket" and not (effective_clob_asset_id or market_id):
            errors.append(
                "For Polymarket orderbook_depth, provide clobAssetId (or legacy alias tokenId) or marketId"
            )
        elif venues == "kalshi" and not ticker:
            errors.append("For Kalshi orderbook_depth, ticker is strictly required")
    elif action == "cross_venue_spread" and venues != "all":
        errors.append("For action='cross_venue_spread', venues must be 'all'")

    clean: dict[str, Any] = {
        "action": action,
        "venues": venues,
        "query": query.strip() if isinstance(query, str) else "",
        "limit": limit,
        "minLiquidityUsd": min_liq,
        "orderSizeUsd": order_size,
        "minSpreadBps": min_spread_bps,
        "minMatchScore": min_match,
        "timeoutSec": timeout_sec,
    }
    if market_id is not None:
        clean["marketId"] = market_id
    if effective_clob_asset_id is not None:
        clean["clobAssetId"] = effective_clob_asset_id
    if ticker is not None:
        clean["ticker"] = ticker
    return errors, clean


def _normalize_domain(raw: str) -> str:
    candidate = raw.strip().lower()
    if "://" in candidate:
        parsed = urllib.parse.urlsplit(candidate)
        candidate = parsed.hostname or ""
    else:
        candidate = candidate.split("/", 1)[0]
        if ":" in candidate and not candidate.startswith("["):
            # Could be IPv6 or host:port; only split single colon host:port
            if candidate.count(":") == 1:
                candidate = candidate.split(":", 1)[0]
    candidate = candidate.rstrip(".")
    return candidate


def _validate_a3(payload: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    allowed_keys = {
        "domains",
        "mode",
        "dkimSelectors",
        "includeHttpHeaders",
        "includeRdap",
        "timeoutSec",
    }
    errors: list[str] = []
    unknown = sorted(set(payload.keys()) - allowed_keys)
    if unknown:
        errors.append(f"Unknown key(s) rejected: {', '.join(unknown)}")

    raw_domains = payload.get("domains")
    normalized_domains: list[str] = []
    if not isinstance(raw_domains, list) or not (1 <= len(raw_domains) <= 10):
        errors.append("domains must be a non-empty list of 1 to 10 unique public domains")
    else:
        seen: set[str] = set()
        for idx, item in enumerate(raw_domains):
            if not isinstance(item, str) or not item.strip():
                errors.append(f"domains[{idx}]: must be a non-empty string")
                continue
            domain = _normalize_domain(item)
            if not domain:
                errors.append(f"domains[{idx}]: empty hostname after normalization")
                continue
            if _is_ip_literal(domain):
                errors.append(f"domains[{idx}]: IP literals are not allowed ('{domain}')")
                continue
            try:
                ascii_domain = domain.encode("idna").decode("ascii").lower()
            except UnicodeError:
                errors.append(f"domains[{idx}]: invalid IDN domain ('{domain}')")
                continue
            if ascii_domain == "localhost" or any(
                ascii_domain.endswith(suf) for suf in A3_RESERVED_SUFFIXES
            ):
                errors.append(f"domains[{idx}]: reserved or local domain rejected ('{ascii_domain}')")
                continue
            labels = ascii_domain.split(".")
            if len(labels) < 2 or len(ascii_domain) > 253 or any(
                not RFC1035_LABEL_RE.match(lbl) for lbl in labels
            ):
                errors.append(f"domains[{idx}]: invalid RFC 1035 public domain ('{ascii_domain}')")
                continue
            if ascii_domain in seen:
                errors.append(f"domains[{idx}]: duplicate normalized domain rejected ('{ascii_domain}')")
                continue
            seen.add(ascii_domain)
            normalized_domains.append(ascii_domain)

    mode = payload.get("mode", "standard")
    if not isinstance(mode, str) or mode not in ("quick", "standard", "deep"):
        errors.append("mode must be 'quick', 'standard', or 'deep'")

    dkim_selectors = payload.get("dkimSelectors", [])
    clean_selectors: list[str] = []
    if not isinstance(dkim_selectors, list) or len(dkim_selectors) > 8:
        errors.append("dkimSelectors must be a list of 0 to 8 unique strings")
    else:
        seen_sel: set[str] = set()
        for idx, sel in enumerate(dkim_selectors):
            if not isinstance(sel, str):
                errors.append(f"dkimSelectors[{idx}]: must be a string")
                continue
            s_norm = sel.strip().lower()
            if ".." in s_norm or not A3_SELECTOR_RE.match(s_norm):
                errors.append(f"dkimSelectors[{idx}]: invalid DNS selector ('{sel}')")
                continue
            if s_norm in seen_sel:
                errors.append(f"dkimSelectors[{idx}]: duplicate selector ('{s_norm}')")
                continue
            seen_sel.add(s_norm)
            clean_selectors.append(s_norm)

    include_headers = payload.get("includeHttpHeaders", True)
    if not isinstance(include_headers, bool):
        errors.append("includeHttpHeaders must be a strict boolean")

    include_rdap = payload.get("includeRdap", True)
    if not isinstance(include_rdap, bool):
        errors.append("includeRdap must be a strict boolean")

    timeout_sec = payload.get("timeoutSec", 15)
    if not _is_strict_int(timeout_sec) or not (5 <= timeout_sec <= 30):
        errors.append("timeoutSec must be an integer between 5 and 30 (booleans rejected)")

    clean = {
        "domains": normalized_domains,
        "mode": mode,
        "dkimSelectors": clean_selectors,
        "includeHttpHeaders": include_headers,
        "includeRdap": include_rdap,
        "timeoutSec": timeout_sec,
    }
    return errors, clean


def _validate_a4(payload: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    allowed_keys = {
        "domains",
        "mode",
        "atsBoardSlugs",
        "includeJobs",
        "includeTechStack",
        "includeStatusPage",
        "includeSecurityGeo",
        "maxJobTitles",
        "timeoutSec",
    }
    errors: list[str] = []
    unknown = sorted(set(payload.keys()) - allowed_keys)
    if unknown:
        errors.append(f"Unknown key(s) rejected: {', '.join(unknown)}")

    raw_domains = payload.get("domains")
    normalized_domains: list[str] = []
    if not isinstance(raw_domains, list) or not (1 <= len(raw_domains) <= 10):
        errors.append("domains must be a non-empty list of 1 to 10 unique public domains")
    else:
        seen: set[str] = set()
        for idx, item in enumerate(raw_domains):
            if not isinstance(item, str) or not item.strip():
                errors.append(f"domains[{idx}]: must be a non-empty string")
                continue
            raw_stripped = item.strip()
            if "://" in raw_stripped:
                parsed = urllib.parse.urlsplit(raw_stripped)
                if parsed.scheme.lower() not in ("http", "https"):
                    errors.append(f"domains[{idx}]: scheme must be http or https")
                    continue
                if parsed.username is not None or parsed.password is not None:
                    errors.append(f"domains[{idx}]: embedded credentials are forbidden")
                    continue
            elif "@" in raw_stripped.split("/", 1)[0]:
                errors.append(f"domains[{idx}]: embedded credentials are forbidden")
                continue
            domain = _normalize_domain(raw_stripped)
            if not domain:
                errors.append(f"domains[{idx}]: empty hostname after normalization")
                continue
            if _is_ip_literal(domain):
                errors.append(f"domains[{idx}]: IP literals are not allowed ('{domain}')")
                continue
            try:
                ascii_domain = domain.encode("idna").decode("ascii").lower()
            except UnicodeError:
                errors.append(f"domains[{idx}]: invalid IDN domain ('{domain}')")
                continue
            if ascii_domain == "localhost" or any(
                ascii_domain.endswith(suf) for suf in A3_RESERVED_SUFFIXES
            ):
                errors.append(f"domains[{idx}]: reserved or local domain rejected ('{ascii_domain}')")
                continue
            labels = ascii_domain.split(".")
            if len(labels) < 2 or len(ascii_domain) > 253 or any(
                not RFC1035_LABEL_RE.match(lbl) for lbl in labels
            ):
                errors.append(f"domains[{idx}]: invalid RFC 1035 public domain ('{ascii_domain}')")
                continue
            if ascii_domain in seen:
                errors.append(f"domains[{idx}]: duplicate normalized domain rejected ('{ascii_domain}')")
                continue
            seen.add(ascii_domain)
            normalized_domains.append(ascii_domain)

    mode = payload.get("mode", "standard")
    if not isinstance(mode, str) or mode not in ("quick", "standard", "deep"):
        errors.append("mode must be 'quick', 'standard', or 'deep'")

    raw_slugs = payload.get("atsBoardSlugs", [])
    clean_slugs: list[str] = []
    if not isinstance(raw_slugs, list) or len(raw_slugs) > 10:
        errors.append("atsBoardSlugs must be a list of 0 to 10 unique lowercase ATS slugs")
    else:
        seen_slugs: set[str] = set()
        for idx, slug in enumerate(raw_slugs):
            if not isinstance(slug, str):
                errors.append(f"atsBoardSlugs[{idx}]: must be a string")
                continue
            s_norm = slug.strip()
            if not A4_SLUG_RE.match(s_norm):
                errors.append(
                    f"atsBoardSlugs[{idx}]: invalid ATS slug ('{slug}'); must match ^[a-z0-9](?:[a-z0-9_-]{{0,61}}[a-z0-9])?$"
                )
                continue
            if s_norm in seen_slugs:
                errors.append(f"atsBoardSlugs[{idx}]: duplicate ATS slug ('{s_norm}')")
                continue
            seen_slugs.add(s_norm)
            clean_slugs.append(s_norm)

    include_jobs = payload.get("includeJobs", True)
    if not isinstance(include_jobs, bool):
        errors.append("includeJobs must be a strict boolean")

    include_tech = payload.get("includeTechStack", True)
    if not isinstance(include_tech, bool):
        errors.append("includeTechStack must be a strict boolean")

    include_status = payload.get("includeStatusPage", True)
    if not isinstance(include_status, bool):
        errors.append("includeStatusPage must be a strict boolean")

    include_sec_geo = payload.get("includeSecurityGeo", True)
    if not isinstance(include_sec_geo, bool):
        errors.append("includeSecurityGeo must be a strict boolean")

    if (
        isinstance(include_jobs, bool)
        and isinstance(include_tech, bool)
        and isinstance(include_status, bool)
        and isinstance(include_sec_geo, bool)
        and not (include_jobs or include_tech or include_status or include_sec_geo)
    ):
        errors.append(
            "At least one include* track (includeJobs, includeTechStack, includeStatusPage, includeSecurityGeo) must be true"
        )

    max_job_titles = payload.get("maxJobTitles", 10)
    if not _is_strict_int(max_job_titles) or not (1 <= max_job_titles <= 25):
        errors.append("maxJobTitles must be an integer between 1 and 25 (booleans rejected)")

    timeout_sec = payload.get("timeoutSec", 15)
    if not _is_strict_int(timeout_sec) or not (5 <= timeout_sec <= 30):
        errors.append("timeoutSec must be an integer between 5 and 30 (booleans rejected)")

    clean = {
        "domains": normalized_domains,
        "mode": mode,
        "atsBoardSlugs": clean_slugs,
        "includeJobs": include_jobs,
        "includeTechStack": include_tech,
        "includeStatusPage": include_status,
        "includeSecurityGeo": include_sec_geo,
        "maxJobTitles": max_job_titles,
        "timeoutSec": timeout_sec,
    }
    return errors, clean


def validate_payload(node: str, payload: Any) -> tuple[bool, dict[str, Any]]:
    if node not in NODES:
        return False, {
            "ok": False,
            "error_code": "UNKNOWN_NODE",
            "charged_events": 0,
            "errors": [f"Unsupported node '{node}'. Choose from: a1, a2, a3, a4."],
        }
    if not isinstance(payload, dict):
        return False, {
            "ok": False,
            "error_code": "VALIDATION_ERROR",
            "charged_events": 0,
            "errors": ["Input payload must be a JSON object."],
        }
    validators = {
        "a1": _validate_a1,
        "a2": _validate_a2,
        "a3": _validate_a3,
        "a4": _validate_a4,
    }
    errors, normalized = validators[node](payload)
    if errors:
        return False, {
            "ok": False,
            "node": node,
            "actor_slug": NODES[node]["actor_slug"],
            "error_code": "VALIDATION_ERROR",
            "charged_events": 0,
            "errors": errors,
        }
    return True, {
        "ok": True,
        "node": node,
        "actor_slug": NODES[node]["actor_slug"],
        "validated_input": normalized,
    }


def list_nodes() -> dict[str, Any]:
    return {
        "publisher": "SignalNodes",
        "publisher_url": PUBLISHER_URL,
        "mcp_endpoint": MCP_ENDPOINT_BASE,
        "toolkit_version": "1.2.0",
        "pure_ppe_platform_usage_included": True,
        "zero_startup_fee": True,
        "zero_charge_on_validation_error": True,
        "nodes": [NODES["a1"], NODES["a2"], NODES["a3"], NODES["a4"]],
    }


def load_demo(demo_key: str) -> dict[str, Any]:
    if demo_key not in DEMO_FILES:
        raise ValueError(f"Unsupported demo target: {demo_key}")
    path = EXAMPLES_DIR / DEMO_FILES[demo_key]
    return json.loads(path.read_text(encoding="utf-8"))


def generate_config(client: str) -> dict[str, Any]:
    if client not in CONFIG_FILES:
        raise ValueError(f"Unsupported client target: {client}")
    path = CONFIGS_DIR / CONFIG_FILES[client]
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    tools_query = ",".join(NODES[k]["actor_slug"] for k in ("a1", "a2", "a3", "a4"))
    mcp_url = f"{MCP_ENDPOINT_BASE}?tools={tools_query}"
    if client == "claude-desktop":
        return {
            "mcpServers": {
                "signalnodes": {
                    "command": "npx",
                    "args": [
                        "-y",
                        "mcp-remote",
                        mcp_url,
                        "--header",
                        "Authorization: Bearer ${APIFY_TOKEN}",
                    ],
                    "env": {"APIFY_TOKEN": "${APIFY_TOKEN}"},
                }
            }
        }
    if client == "vscode":
        return {
            "inputs": [
                {
                    "type": "promptString",
                    "id": "apify_token",
                    "description": "Apify Personal API Token",
                    "password": True,
                }
            ],
            "servers": {
                "signalnodes": {
                    "type": "http",
                    "url": mcp_url,
                    "headers": {"Authorization": "Bearer ${APIFY_TOKEN}"},
                }
            },
        }
    if client == "windsurf":
        return {
            "mcpServers": {
                "signalnodes": {
                    "serverUrl": mcp_url,
                    "headers": {"Authorization": "Bearer ${APIFY_TOKEN}"},
                }
            }
        }
    return {
        "mcpServers": {
            "signalnodes": {
                "url": mcp_url,
                "headers": {"Authorization": "Bearer ${APIFY_TOKEN}"},
            }
        }
    }


def run_actor(node: str, raw_payload: Any, token: str | None = None) -> tuple[int, Any]:
    is_valid, validation_result = validate_payload(node, raw_payload)
    if not is_valid:
        return 2, validation_result

    resolved_token = (token if token is not None else os.environ.get("APIFY_TOKEN", "")).strip()
    if not resolved_token:
        return 1, {
            "ok": False,
            "error_code": "MISSING_APIFY_TOKEN",
            "charged_events": 0,
            "message": "Set the APIFY_TOKEN environment variable before using --run, or use --demo for offline zero-token replay.",
        }

    api_actor_id = NODES[node]["api_actor_id"]
    endpoint = f"{APIFY_ACTS_URL}/{api_actor_id}/run-sync-get-dataset-items"
    validated_input = validation_result["validated_input"]
    body_bytes = json.dumps(validated_input).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=body_bytes,
        method="POST",
        headers={
            "Authorization": f"Bearer {resolved_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "signalnodes-mcp-toolkit/1.2",
        },
    )
    http_timeout = int(validated_input.get("timeoutSec", 20)) + 45
    try:
        with urllib.request.urlopen(req, timeout=http_timeout) as resp:
            raw_body = resp.read().decode("utf-8")
            parsed = json.loads(raw_body) if raw_body.strip() else []
            return 0, {
                "ok": True,
                "node": node,
                "actor_slug": NODES[node]["actor_slug"],
                "endpoint": endpoint,
                "items": parsed,
            }
    except urllib.error.HTTPError as exc:
        return 1, {
            "ok": False,
            "error_code": "APIFY_HTTP_ERROR",
            "http_status": exc.code,
            "actor_slug": NODES[node]["actor_slug"],
            "message": f"Apify API returned HTTP {exc.code}. Verify your APIFY_TOKEN and account balance.",
        }
    except urllib.error.URLError as exc:
        return 1, {
            "ok": False,
            "error_code": "NETWORK_ERROR",
            "actor_slug": NODES[node]["actor_slug"],
            "message": f"Network request failed: {exc.reason}",
        }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="signalnodes-mcp",
        description="Zero-dependency client CLI for SignalNodes read-only Pay-Per-Event Apify MCP Actors.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--list",
        action="store_true",
        help="List all 4 SignalNodes MCP Actors, pricing, Store URLs, and input fields.",
    )
    group.add_argument(
        "--demo",
        choices=("a1", "a2", "a3", "a4", "invalid"),
        help="Replay a sanitized offline sample output JSON (zero API token, zero cost).",
    )
    group.add_argument(
        "--gen-config",
        dest="gen_config",
        choices=("claude-desktop", "cursor", "vscode", "windsurf"),
        help="Output a ready-to-use MCP client JSON config template.",
    )
    group.add_argument(
        "--validate",
        choices=("a1", "a2", "a3", "a4"),
        help="Run local offline pre-flight validation on --input JSON before calling Apify.",
    )
    group.add_argument(
        "--run",
        choices=("a1", "a2", "a3", "a4"),
        help="Validate locally and invoke the public Apify Actor synchronously using APIFY_TOKEN.",
    )
    parser.add_argument(
        "--input",
        dest="input_json",
        help="JSON string payload for --validate or --run.",
    )
    return parser


def _parse_input_arg(raw_json: str | None) -> tuple[bool, Any]:
    if raw_json is None or not raw_json.strip():
        return False, {
            "ok": False,
            "error_code": "VALIDATION_ERROR",
            "charged_events": 0,
            "errors": ["--input '<json>' is required for --validate and --run."],
        }
    try:
        return True, json.loads(raw_json)
    except json.JSONDecodeError as exc:
        return False, {
            "ok": False,
            "error_code": "INVALID_JSON",
            "charged_events": 0,
            "errors": [f"Malformed JSON input: {exc.msg}"],
        }


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        print(json.dumps(list_nodes(), indent=2))
        return 0

    if args.demo:
        print(json.dumps(load_demo(args.demo), indent=2))
        return 0

    if args.gen_config:
        print(json.dumps(generate_config(args.gen_config), indent=2))
        return 0

    if args.validate:
        ok_json, parsed = _parse_input_arg(args.input_json)
        if not ok_json:
            print(json.dumps(parsed, indent=2))
            return 2
        ok_val, result = validate_payload(args.validate, parsed)
        print(json.dumps(result, indent=2))
        return 0 if ok_val else 2

    if args.run:
        ok_json, parsed = _parse_input_arg(args.input_json)
        if not ok_json:
            print(json.dumps(parsed, indent=2))
            return 2
        exit_code, result = run_actor(args.run, parsed)
        print(json.dumps(result, indent=2))
        return exit_code

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
