import sys; sys.dont_write_bytecode = True

import io
import json
import urllib.error
from pathlib import Path
from unittest.mock import patch

import pytest

from src import signalnodes_cli as cli

REPO_ROOT = Path(__file__).resolve().parent.parent


class _FakeResponse:
    def __init__(self, payload: object, status: int = 200) -> None:
        self._body = json.dumps(payload).encode("utf-8")
        self.status = status

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


def _run_main(argv: list[str], capsys: pytest.CaptureFixture[str]) -> tuple[int, dict]:
    code = cli.main(argv)
    captured = capsys.readouterr()
    return code, json.loads(captured.out)


# --- 1. --list tests ---


def test_cli_list_returns_four_nodes(capsys: pytest.CaptureFixture[str]) -> None:
    code, data = _run_main(["--list"], capsys)
    assert code == 0
    assert data["publisher"] == "SignalNodes"
    assert data["publisher_url"] == "https://apify.com/signalnodes"
    assert data["zero_startup_fee"] is True
    assert len(data["nodes"]) == 4
    slugs = [n["actor_slug"] for n in data["nodes"]]
    assert slugs == [
        "signalnodes/ecommerce-store-audit-mcp",
        "signalnodes/prediction-markets-intel-mcp",
        "signalnodes/domain-security-deliverability-mcp",
        "signalnodes/b2b-company-signals-radar-mcp",
    ]


def test_cli_list_transparent_pricing(capsys: pytest.CaptureFixture[str]) -> None:
    code, data = _run_main(["--list"], capsys)
    assert code == 0
    assert data["toolkit_version"] == "1.2.0"
    assert data["pure_ppe_platform_usage_included"] is True
    prices = {n["id"]: (n["unit_price_usd"], n["actor_start_fee_usd"]) for n in data["nodes"]}
    assert prices == {
        "a1": (0.015, 0.0),
        "a2": (0.01, 0.0),
        "a3": (0.015, 0.0),
        "a4": (0.015, 0.0),
    }
    by_id = {n["id"]: n for n in data["nodes"]}
    assert by_id["a1"]["name"] == "Shopify Store & Product Feed Audit (Google Shopping) MCP"
    assert by_id["a4"]["name"] == "B2B Company Signals & ATS Hiring Radar MCP (Greenhouse/Lever)"
    for node_id in ("a1", "a2", "a3", "a4"):
        assert by_id[node_id]["platform_usage_included"] is True
        assert "Pure Pay-Per-Event" in by_id[node_id]["pricing_model"]
        assert set(by_id[node_id]["store_discounts"].keys()) == {"bronze", "silver", "gold"}
        assert by_id[node_id]["public_task_url"].startswith("https://apify.com/signalnodes/")
    for p15_node in ("a1", "a3", "a4"):
        assert by_id[p15_node]["store_discounts"]["bronze"]["price_per_1k_usd"] == 14.25
        assert by_id[p15_node]["store_discounts"]["silver"]["price_per_1k_usd"] == 13.5
        assert by_id[p15_node]["store_discounts"]["gold"]["price_per_1k_usd"] == 12.0
    for geo_node in ("a1", "a3", "a4"):
        assert by_id[geo_node]["geo_signals"] == ["llms_txt_present", "ai_crawlers_allowed"]


# --- 2. --demo tests ---


@pytest.mark.parametrize(
    ("target", "expected_key", "expected_val"),
    [
        ("a1", "actor", "signalnodes/ecommerce-store-audit-mcp"),
        ("a2", "actor", "signalnodes/prediction-markets-intel-mcp"),
        ("a3", "actor", "signalnodes/domain-security-deliverability-mcp"),
        ("a4", "actor", "signalnodes/b2b-company-signals-radar-mcp"),
        ("invalid", "error_code", "VALIDATION_ERROR"),
    ],
)
def test_cli_demo_all_targets(
    target: str, expected_key: str, expected_val: str, capsys: pytest.CaptureFixture[str]
) -> None:
    code, data = _run_main(["--demo", target], capsys)
    assert code == 0
    assert data[expected_key] == expected_val
    if target == "invalid":
        assert data["charged_events"] == 0
    else:
        assert data["charged"] is True
    if target in ("a1", "a3", "a4"):
        assert isinstance(data["llms_txt_present"], bool)
        assert isinstance(data["ai_crawlers_allowed"], dict)
        assert set(data["ai_crawlers_allowed"].keys()) == {
            "GPTBot",
            "ClaudeBot",
            "PerplexityBot",
            "Google-Extended",
        }


# --- 3. --gen-config tests ---


@pytest.mark.parametrize("client", ["claude-desktop", "cursor", "vscode", "windsurf"])
def test_cli_gen_config_all_clients(client: str, capsys: pytest.CaptureFixture[str]) -> None:
    code, data = _run_main(["--gen-config", client], capsys)
    assert code == 0
    serialized = json.dumps(data)
    assert "https://mcp.apify.com/" in serialized
    assert "${APIFY_TOKEN}" in serialized
    assert "signalnodes/ecommerce-store-audit-mcp" in serialized
    assert "signalnodes/prediction-markets-intel-mcp" in serialized
    assert "signalnodes/domain-security-deliverability-mcp" in serialized
    assert "signalnodes/b2b-company-signals-radar-mcp" in serialized


# --- 4. --validate tests (valid payloads) ---


def test_validate_a1_valid(capsys: pytest.CaptureFixture[str]) -> None:
    payload = json.dumps(
        {
            "storeUrls": ["https://shop.example.com"],
            "mode": "standard",
            "maxProductSamples": 3,
            "maxImageSamples": 6,
            "timeoutSec": 25,
        }
    )
    code, data = _run_main(["--validate", "a1", "--input", payload], capsys)
    assert code == 0
    assert data["ok"] is True
    assert data["validated_input"]["mode"] == "standard"


def test_validate_a2_search_and_orderbook_and_spread(capsys: pytest.CaptureFixture[str]) -> None:
    for body in (
        {"action": "search_markets", "venues": "all", "query": "", "limit": 5},
        {"action": "orderbook_depth", "venues": "polymarket", "clobAssetId": "1234567890", "orderSizeUsd": 500},
        {"action": "orderbook_depth", "venues": "polymarket", "tokenId": "1234567890", "orderSizeUsd": 500},
        {
            "action": "orderbook_depth",
            "venues": "polymarket",
            "clobAssetId": "1234567890",
            "tokenId": "1234567890",
        },
        {"action": "orderbook_depth", "venues": "kalshi", "ticker": "KXFED-26DEC-CUT25"},
        {"action": "cross_venue_spread", "venues": "all", "minSpreadBps": 75, "minMatchScore": 0.5},
    ):
        code, data = _run_main(["--validate", "a2", "--input", json.dumps(body)], capsys)
        assert code == 0
        assert data["ok"] is True
        if body.get("venues") == "polymarket":
            assert data["validated_input"]["clobAssetId"] == "1234567890"
            assert "tokenId" not in data["validated_input"]


def test_validate_a2_rejects_conflicting_clob_asset_and_legacy_token_id(
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = json.dumps(
        {
            "action": "orderbook_depth",
            "venues": "polymarket",
            "clobAssetId": "1111111111",
            "tokenId": "2222222222",
        }
    )
    code, data = _run_main(["--validate", "a2", "--input", payload], capsys)
    assert code == 2
    assert data["error_code"] == "VALIDATION_ERROR"
    assert data["charged_events"] == 0
    assert any("Conflicting clobAssetId" in e for e in data["errors"])


def test_validate_a3_valid_normalizes_domains(capsys: pytest.CaptureFixture[str]) -> None:
    payload = json.dumps(
        {
            "domains": ["HTTPS://Stripe.COM/path", "cloudflare.com."],
            "mode": "deep",
            "dkimSelectors": ["google", "selector1"],
            "includeHttpHeaders": True,
            "includeRdap": False,
            "timeoutSec": 20,
        }
    )
    code, data = _run_main(["--validate", "a3", "--input", payload], capsys)
    assert code == 0
    assert data["ok"] is True
    assert data["validated_input"]["domains"] == ["stripe.com", "cloudflare.com"]


def test_validate_a4_valid_normalizes_domains_and_slugs(capsys: pytest.CaptureFixture[str]) -> None:
    payload = json.dumps(
        {
            "domains": ["HTTPS://Stripe.COM/jobs", "linear.app."],
            "mode": "standard",
            "atsBoardSlugs": ["stripe", "linear"],
            "includeJobs": True,
            "includeTechStack": True,
            "includeStatusPage": True,
            "includeSecurityGeo": True,
            "maxJobTitles": 10,
            "timeoutSec": 15,
        }
    )
    code, data = _run_main(["--validate", "a4", "--input", payload], capsys)
    assert code == 0
    assert data["ok"] is True
    assert data["actor_slug"] == "signalnodes/b2b-company-signals-radar-mcp"
    assert data["validated_input"]["domains"] == ["stripe.com", "linear.app"]
    assert data["validated_input"]["atsBoardSlugs"] == ["stripe", "linear"]


# --- 5. --validate tests (invalid / SSRF / bounds / schema-stripping defenses) ---


def test_validate_a1_rejects_unknown_key(capsys: pytest.CaptureFixture[str]) -> None:
    payload = json.dumps({"storeUrls": ["https://shop.example.com"], "extraKey": 1})
    code, data = _run_main(["--validate", "a1", "--input", payload], capsys)
    assert code == 2
    assert data["error_code"] == "VALIDATION_ERROR"
    assert data["charged_events"] == 0
    assert any("Unknown key" in e for e in data["errors"])


@pytest.mark.parametrize(
    "bad_url",
    [
        "http://127.0.0.1/admin",
        "http://169.254.169.254/latest/meta-data/",
        "https://10.0.0.1/",
        "https://192.168.1.10/",
        "https://100.64.0.1/",
        "https://[::ffff:127.0.0.1]/",
        "http://localhost:8080/",
        "https://internal.local/",
        "https://user:pass" + "@" + "shop.example.com/",
        "ftp://shop.example.com/",
    ],
)
def test_validate_a1_blocks_ssrf_and_unsafe_urls(
    bad_url: str, capsys: pytest.CaptureFixture[str]
) -> None:
    payload = json.dumps({"storeUrls": [bad_url]})
    code, data = _run_main(["--validate", "a1", "--input", payload], capsys)
    assert code == 2
    assert data["error_code"] == "VALIDATION_ERROR"
    assert data["charged_events"] == 0


def test_validate_a1_rejects_bool_as_int_and_out_of_range(capsys: pytest.CaptureFixture[str]) -> None:
    payload = json.dumps(
        {
            "storeUrls": ["https://shop.example.com"],
            "maxProductSamples": True,
            "timeoutSec": 999,
        }
    )
    code, data = _run_main(["--validate", "a1", "--input", payload], capsys)
    assert code == 2
    assert len(data["errors"]) >= 2


def test_validate_a2_blocks_path_traversal_and_venue_mismatch(
    capsys: pytest.CaptureFixture[str],
) -> None:
    bad1 = json.dumps({"action": "orderbook_depth", "venues": "kalshi", "ticker": "../evil"})
    code1, data1 = _run_main(["--validate", "a2", "--input", bad1], capsys)
    assert code1 == 2
    assert data1["error_code"] == "VALIDATION_ERROR"

    bad2 = json.dumps({"action": "orderbook_depth", "venues": "all"})
    code2, data2 = _run_main(["--validate", "a2", "--input", bad2], capsys)
    assert code2 == 2
    assert any("polymarket" in e for e in data2["errors"])

    bad3 = json.dumps({"action": "cross_venue_spread", "venues": "polymarket"})
    code3, data3 = _run_main(["--validate", "a2", "--input", bad3], capsys)
    assert code3 == 2
    assert any("cross_venue_spread" in e for e in data3["errors"])


def test_validate_a3_blocks_ip_duplicates_reserved_and_bad_selector(
    capsys: pytest.CaptureFixture[str],
) -> None:
    bad_ip = json.dumps({"domains": ["169.254.169.254"]})
    code1, data1 = _run_main(["--validate", "a3", "--input", bad_ip], capsys)
    assert code1 == 2
    assert any("IP literals" in e for e in data1["errors"])

    dup = json.dumps({"domains": ["stripe.com", "HTTPS://STRIPE.COM/"]})
    code2, data2 = _run_main(["--validate", "a3", "--input", dup], capsys)
    assert code2 == 2
    assert any("duplicate" in e for e in data2["errors"])

    bad_sel = json.dumps({"domains": ["stripe.com"], "dkimSelectors": ["bad..sel"], "timeoutSec": False})
    code3, data3 = _run_main(["--validate", "a3", "--input", bad_sel], capsys)
    assert code3 == 2
    assert len(data3["errors"]) >= 2


def test_validate_a4_blocks_ssrf_unknown_keys_bad_slugs_and_all_disabled(
    capsys: pytest.CaptureFixture[str],
) -> None:
    bad_ip = json.dumps({"domains": ["169.254.169.254"]})
    code1, data1 = _run_main(["--validate", "a4", "--input", bad_ip], capsys)
    assert code1 == 2
    assert data1["error_code"] == "VALIDATION_ERROR"
    assert data1["charged_events"] == 0
    assert any("IP literals" in e for e in data1["errors"])

    bad_creds = json.dumps({"domains": ["https://user:pass" + "@" + "stripe.com/"]})
    code2, data2 = _run_main(["--validate", "a4", "--input", bad_creds], capsys)
    assert code2 == 2
    assert any("embedded credentials" in e for e in data2["errors"])

    bad_tracks = json.dumps(
        {
            "domains": ["stripe.com"],
            "includeJobs": False,
            "includeTechStack": False,
            "includeStatusPage": False,
            "includeSecurityGeo": False,
            "maxJobTitles": True,
            "atsBoardSlugs": ["Bad_Slug!"],
            "unknownField": 1,
        }
    )
    code3, data3 = _run_main(["--validate", "a4", "--input", bad_tracks], capsys)
    assert code3 == 2
    assert data3["charged_events"] == 0
    assert len(data3["errors"]) >= 4


def test_validate_rejects_malformed_json(capsys: pytest.CaptureFixture[str]) -> None:
    code, data = _run_main(["--validate", "a1", "--input", "{not-json"], capsys)
    assert code == 2
    assert data["error_code"] == "INVALID_JSON"
    assert data["charged_events"] == 0


# --- 6. --run tests (100% offline mocked HTTP) ---


def test_run_aborts_locally_on_invalid_input_without_network(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("APIFY_TOKEN", "dummy-test-token-value")
    with patch("urllib.request.urlopen") as mock_open:
        code, data = _run_main(
            ["--run", "a3", "--input", '{"domains":["169.254.169.254"]}'],
            capsys,
        )
        assert code == 2
        assert data["error_code"] == "VALIDATION_ERROR"
        assert data["charged_events"] == 0
        mock_open.assert_not_called()


def test_run_requires_apify_token_env(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("APIFY_TOKEN", raising=False)
    code, data = _run_main(
        ["--run", "a2", "--input", '{"action":"search_markets","venues":"all","limit":2}'],
        capsys,
    )
    assert code == 1
    assert data["error_code"] == "MISSING_APIFY_TOKEN"


def test_run_calls_public_apify_endpoint_and_returns_items(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("APIFY_TOKEN", "fake-token-for-unit-test")
    captured_req = {}

    def fake_urlopen(req, timeout=0):
        captured_req["url"] = req.full_url
        captured_req["method"] = req.get_method()
        captured_req["auth"] = req.get_header("Authorization")
        captured_req["body"] = json.loads(req.data.decode("utf-8"))
        captured_req["timeout"] = timeout
        return _FakeResponse([{"domain": "stripe.com", "compliance_score": 90, "risk_grade": "GREEN"}])

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        code, data = _run_main(
            ["--run", "a3", "--input", '{"domains":["stripe.com"],"mode":"standard"}'],
            capsys,
        )

    assert code == 0
    assert data["ok"] is True
    assert captured_req["method"] == "POST"
    assert (
        captured_req["url"]
        == "https://api.apify.com/v2/acts/signalnodes~domain-security-deliverability-mcp/run-sync-get-dataset-items"
    )
    assert captured_req["auth"] == "Bearer fake-token-for-unit-test"
    assert captured_req["body"]["domains"] == ["stripe.com"]
    assert data["items"][0]["risk_grade"] == "GREEN"


def test_run_a4_calls_public_apify_endpoint_and_blocks_ssrf_locally(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("APIFY_TOKEN", "fake-token-for-a4-test")
    captured_req = {}

    def fake_urlopen(req, timeout=0):
        captured_req["url"] = req.full_url
        captured_req["body"] = json.loads(req.data.decode("utf-8"))
        return _FakeResponse([{"domain": "stripe.com", "ats_provider": "greenhouse", "open_roles_count": 726}])

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        code, data = _run_main(
            ["--run", "a4", "--input", '{"domains":["stripe.com"],"mode":"standard"}'],
            capsys,
        )
    assert code == 0
    assert data["ok"] is True
    assert (
        captured_req["url"]
        == "https://api.apify.com/v2/acts/signalnodes~b2b-company-signals-radar-mcp/run-sync-get-dataset-items"
    )
    assert data["items"][0]["ats_provider"] == "greenhouse"

    with patch("urllib.request.urlopen") as mock_open:
        code_bad, data_bad = _run_main(
            ["--run", "a4", "--input", '{"domains":["169.254.169.254"]}'],
            capsys,
        )
    assert code_bad == 2
    assert data_bad["error_code"] == "VALIDATION_ERROR"
    assert data_bad["charged_events"] == 0
    mock_open.assert_not_called()


def test_run_http_error_does_not_leak_token(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    secret_sentinel = "UNIT-TEST-SENTINEL-TOKEN-999"
    monkeypatch.setenv("APIFY_TOKEN", secret_sentinel)
    http_err = urllib.error.HTTPError(
        url="https://api.apify.com/v2/acts/signalnodes~prediction-markets-intel-mcp/run-sync-get-dataset-items",
        code=401,
        msg="Unauthorized",
        hdrs=None,
        fp=io.BytesIO(b'{"error":"unauthorized"}'),
    )
    with patch("urllib.request.urlopen", side_effect=http_err):
        code, data = _run_main(
            ["--run", "a2", "--input", '{"action":"search_markets","venues":"all"}'],
            capsys,
        )

    assert code == 1
    assert data["error_code"] == "APIFY_HTTP_ERROR"
    assert data["http_status"] == 401
    assert secret_sentinel not in json.dumps(data)


# --- 7. Static repository asset validation tests ---


def test_all_config_files_valid_and_token_safe() -> None:
    expected_json = [
        "claude-desktop.json",
        "cursor-mcp.json",
        "vscode-mcp.json",
        "windsurf-mcp.json",
    ]
    for filename in expected_json:
        raw = (REPO_ROOT / "configs" / filename).read_text(encoding="utf-8")
        parsed = json.loads(raw)
        assert isinstance(parsed, dict)
        assert "https://mcp.apify.com/" in raw
        assert "${APIFY_TOKEN}" in raw
        assert "signalnodes/b2b-company-signals-radar-mcp" in raw

    shell_text = (REPO_ROOT / "configs" / "claude-code-cli.sh").read_text(encoding="utf-8")
    assert "claude mcp add" in shell_text
    assert "https://mcp.apify.com/" in shell_text
    assert "${APIFY_TOKEN}" in shell_text
    assert "signalnodes/b2b-company-signals-radar-mcp" in shell_text


def test_n8n_workflow_json_structure_and_connections() -> None:
    wf_path = REPO_ROOT / "workflows" / "n8n-signalnodes-compliance-workflow.json"
    wf = json.loads(wf_path.read_text(encoding="utf-8"))
    assert isinstance(wf["name"], str) and wf["name"]
    assert isinstance(wf["nodes"], list) and len(wf["nodes"]) >= 9
    assert isinstance(wf["connections"], dict)
    node_names = {n["name"] for n in wf["nodes"]}
    assert "Workflow Overview & Setup" in node_names
    assert "A1 Shopify Storefront & GEO Audit" in node_names
    assert "A3 Domain Security Audit" in node_names
    assert "Classify Combined Risk" in node_names
    assert "Alert Required?" in node_names
    by_name = {n["name"]: n for n in wf["nodes"]}
    assert "llms_txt_present" in by_name["Classify Combined Risk"]["parameters"]["jsCode"]
    assert "ai_crawlers_allowed" in by_name["Classify Combined Risk"]["parameters"]["jsCode"]
    assert "n8n-nodes-apify" in by_name["Workflow Overview & Setup"]["parameters"]["content"]
    for src_name, edges in wf["connections"].items():
        assert src_name in node_names
        for branch in edges.get("main", []):
            for target in branch:
                assert target["node"] in node_names


def test_all_example_json_files_valid_and_complete() -> None:
    expected = {
        "a1-storefront-audit.json": ("risk_grade", "YELLOW"),
        "a2-prediction-markets.json": ("action", "search_markets"),
        "a3-domain-security-audit.json": ("deliverability_verdict", "READY"),
        "a4-b2b-company-signals.json": ("ats_provider", "greenhouse"),
        "zero-charge-validation-error.json": ("charged_events", 0),
    }
    for filename, (key, val) in expected.items():
        data = json.loads((REPO_ROOT / "examples" / filename).read_text(encoding="utf-8"))
        assert data[key] == val
        if filename in (
            "a1-storefront-audit.json",
            "a3-domain-security-audit.json",
            "a4-b2b-company-signals.json",
        ):
            assert data["llms_txt_present"] is True
            assert data["ai_crawlers_allowed"] == {
                "GPTBot": True,
                "ClaudeBot": True,
                "PerplexityBot": True,
                "Google-Extended": True,
            }


def test_repo_hygiene_no_forbidden_manifests_or_leaks() -> None:
    for forbidden in ("glama.json", "smithery.yaml", "server.json"):
        assert not (REPO_ROOT / forbidden).exists(), f"Forbidden manifest found: {forbidden}"
    secret_prefix = "apify_" + "api_"
    local_drive = "D:" + "\\"
    c_users = "C:" + "\\" + "Users" + "\\"
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        assert secret_prefix not in text, f"Possible Apify token prefix in {path}"
        assert local_drive not in text, f"Local D drive path leaked in {path}"
        assert c_users not in text, f"Local C Users path leaked in {path}"
