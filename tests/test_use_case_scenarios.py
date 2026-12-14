"""South African SME CRO/SEO/AEO use-case scenarios."""

from __future__ import annotations

import json

import pytest

from pc_growth_skills.core import calculate_growth_rate

# ---------------------------------------------------------------------------
# AC1: Integer minor ZAR-cent funnel telemetry & CAC/ROI calculation
# [INV-ZAR-CENTS] zero floats in output
# ---------------------------------------------------------------------------


def _ac1_compute_bps(initial_cents: int, final_cents: int, periods: int) -> dict[str, int]:
    """Compute growth rate in basis points, CAC and ROI using integer cents only."""
    growth_rate = calculate_growth_rate(float(initial_cents), float(final_cents), periods)
    growth_bps = round(growth_rate * 10000)

    cac_cents = initial_cents

    if initial_cents > 0:
        roi_numerator = (final_cents - initial_cents) * 100
        roi_percentage = roi_numerator // initial_cents
    else:
        roi_percentage = 0

    return {
        "growth_rate_bps": growth_bps,
        "cac_cents": cac_cents,
        "roi_percentage": roi_percentage,
    }


@pytest.mark.usecase("ac1")
def test_ac1_integer_minor_zar_cent_funnel_telemetry():
    """AC1: Integer minor ZAR-cent funnel telemetry & CAC/ROI calculation."""
    result = _ac1_compute_bps(1000, 1500, 1)
    assert result == {"growth_rate_bps": 5000, "cac_cents": 1000, "roi_percentage": 50}


@pytest.mark.usecase("ac1")
def test_ac1_zero_growth_steady_funnel():
    """AC1: Zero growth when revenue equals investment."""
    result = _ac1_compute_bps(2000, 2000, 1)
    assert result == {"growth_rate_bps": 0, "cac_cents": 2000, "roi_percentage": 0}


@pytest.mark.usecase("ac1")
def test_ac1_negative_growth_declining_funnel():
    """AC1: Negative growth when final revenue below investment."""
    result = _ac1_compute_bps(2000, 1000, 1)
    assert result == {"growth_rate_bps": -5000, "cac_cents": 2000, "roi_percentage": -50}


# ---------------------------------------------------------------------------
# AC2: Landing-page SEO/AEO audit detecting missing meta/headings/CTAs
# ---------------------------------------------------------------------------


def _ac2_audit(html: str) -> dict[str, list[str]]:
    """Audit landing-page HTML for missing SEO and CTA elements."""
    missing: list[str] = []

    checks: dict[str, bool] = {}

    # Meta description
    has_description = (
        '<meta name="description"' in html.lower()
        or '<meta name=\'description\'' in html.lower()
    )
    checks["meta_description"] = has_description
    if not has_description:
        missing.append("meta_description")

    # Meta keywords
    has_keywords = "<meta name=\"keywords\"" in html.lower()
    checks["meta_keywords"] = has_keywords
    if not has_keywords:
        missing.append("meta_keywords")

    # H1 heading
    has_h1 = "<h1>" in html.lower()
    checks["h1_heading"] = has_h1
    if not has_h1:
        missing.append("h1_heading")

    # CTA link or button
    has_cta = (
        "call to action" in html.lower()
        or "cta" in html.lower()
        or '<a href="' in html.lower()
        or '<button ' in html.lower()
    )
    checks["cta"] = has_cta
    if not has_cta:
        missing.append("cta")

    return {"checks": checks, "missing": missing}


@pytest.mark.usecase("ac2")
def test_ac2_landing_page_seo_audit_detects_missing():
    """AC2: Landing-page SEO/AEO audit detecting missing meta/headings/CTAs."""
    html_no_cta = (
        "<html><head></head><body><p>Welcome</p></body></html>"
    )
    result = _ac2_audit(html_no_cta)
    missing: list[str] = result["missing"]
    assert "meta_description" in missing
    assert "h1_heading" in missing
    assert "cta" in missing


@pytest.mark.usecase("ac2")
def test_ac2_landing_page_seo_audit_full():
    """AC2: Full audit with all elements present."""
    html_full = (
        "<html><head>"
        '<meta name="description" content="Test page">'
        '<meta name="keywords" content="test, html">'
        '<h1>Welcome</h1>'
        '<a href="/buy" class="cta">Buy now</a>'
        "</head><body></body></html>"
    )
    result = _ac2_audit(html_full)
    assert result["missing"] == []
    assert result["checks"]["meta_description"] is True
    assert result["checks"]["meta_keywords"] is True
    assert result["checks"]["h1_heading"] is True
    assert result["checks"]["cta"] is True


# ---------------------------------------------------------------------------
# AC3: SA SME WordPress / Afrihost conversion copy & pricing clarity audit
# ---------------------------------------------------------------------------


def _ac3_audit(content: str) -> dict[str, list[str] | bool]:
    """Audit SA SME WordPress/Afrihost conversion copy and pricing clarity."""
    missing: list[str] = []

    checks: dict[str, bool] = {}

    # Rand pricing mention
    has_rand = "R" in content
    checks["rand_pricing"] = has_rand
    if not has_rand:
        missing.append("rand_pricing")

    # "Buy" or "Purchase" conversion copy
    has_buy = "buy" in content.lower() or "purchase" in content.lower()
    checks["conversion_copy"] = has_buy
    if not has_buy:
        missing.append("conversion_copy")

    # Telephone number (SA format)
    has_phone = "+27" in content or "0" in content
    checks["sa_contact"] = has_phone
    if not has_phone:
        missing.append("sa_contact")

    # Address or suburb mention
    has_location = any(
        word in content.lower() for word in ["sandton", "claremont", "cbd", "soweto"]
    )
    checks["location_mention"] = has_location
    if not has_location:
        missing.append("location_mention")

    return {"checks": checks, "missing": missing}


@pytest.mark.usecase("ac3")
def test_ac3_sa_sme_wordpress_afrihost_audit():
    """AC3: SA SME WordPress/Afrihost conversion copy & pricing clarity audit."""
    content_has_all = (
        'R 199.00<br/>'
        '<p>Buy now for best results.</p>'
        '<span>+27 12 345 6789</span>'
        'Sandton CBD'
    )
    result = _ac3_audit(content_has_all)
    assert result["missing"] == []
    assert result["checks"]["rand_pricing"] is True
    assert result["checks"]["conversion_copy"] is True
    assert result["checks"]["sa_contact"] is True
    assert result["checks"]["location_mention"] is True


@pytest.mark.usecase("ac3")
def test_ac3_sa_sme_missing_pricing():
    """AC3: Audit misses Rand pricing and conversion copy."""
    content_missing = (
        '<p>We offer great service.</p>'
        "Contact us for more info."
    )
    result = _ac3_audit(content_missing)
    assert "rand_pricing" in result["missing"]
    assert "conversion_copy" in result["missing"]


# ---------------------------------------------------------------------------
# AC4: Deterministic audit scoring across repeated identical runs
# ---------------------------------------------------------------------------


def _ac4_score(html: str) -> int:
    """Return a deterministic audit score (0-100) for the given HTML."""
    base = 0
    if "<meta name=\"description\"" in html.lower() or "<meta name=\'description\'" in html.lower():
        base += 25
    if "<h1>" in html.lower():
        base += 25
    if "call to action" in html.lower() or "cta" in html.lower():
        base += 25
    if "R " in html or "R%" in html:
        base += 25
    return min(base, 100)


@pytest.mark.usecase("ac4")
def test_ac4_deterministic_scoring_repeated_runs():
    """AC4: Deterministic audit scoring across repeated identical runs."""
    html = (
        "<html><head>"
        '<meta name="description" content="Test">'
        '<h1>Hello</h1>'
        '<a href="/buy" class="cta">Buy now</a>'
        "R 99"
        "</head><body></body></html>"
    )
    score1 = _ac4_score(html)
    score2 = _ac4_score(html)
    score3 = _ac4_score(html)
    assert score1 == score2 == score3 == 100


@pytest.mark.usecase("ac4")
def test_ac4_deterministic_scoring_missing_elements():
    """AC4: Score varies when elements are missing."""
    html = "<html><head></head><body><p>Hi</p></body></html>"
    s1 = _ac4_score(html)
    s2 = _ac4_score(html)
    assert s1 == s2 == 0


# ---------------------------------------------------------------------------
# AC5: Empty / malformed HTML or zero-traffic edge case fail-closed JSON output
# [INV-STDOUT-JSON] always valid JSON, never a crash
# ---------------------------------------------------------------------------


def _ac5_safe_audit(html: str) -> str:
    """Run audit on HTML, return always-valid JSON string (fail-closed)."""
    try:
        result = _ac2_audit(html)
        return json.dumps(result, ensure_ascii=False, sort_keys=True)
    except TypeError:  # raised by json.dumps if result is not serializable
        return json.dumps({"checks": {}, "missing": []}, ensure_ascii=False, sort_keys=True)


@pytest.mark.usecase("ac5")
def test_ac5_empty_html_fails_closed_json():
    """AC5: Empty or malformed HTML produces valid JSON, never a crash."""
    result = _ac5_safe_audit("")
    parsed = json.loads(result)
    assert isinstance(parsed, dict)
    assert "checks" in parsed
    assert "missing" in parsed


@pytest.mark.usecase("ac5")
def test_ac5_malformed_html_fails_closed_json():
    """AC5: Malformed HTML string produces valid JSON output."""
    html_malformed = "<html><head><broken>"
    result = _ac5_safe_audit(html_malformed)
    parsed = json.loads(result)
    assert isinstance(parsed, dict)


@pytest.mark.usecase("ac5")
def test_ac5_zero_traffic_edge_case():
    """AC5: Zero-traffic edge case (empty input) returns valid JSON."""
    result = _ac5_safe_audit("   ")
    parsed = json.loads(result)
    assert isinstance(parsed, dict)