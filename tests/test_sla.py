import csv
import os
from pathlib import Path

import allure
import pytest

from src.config import settings

REPORTS_DIR = Path(os.getenv("REPORTS_DIR", "reports"))
STATS_CSV = REPORTS_DIR / "stats_stats.csv"
HTML_REPORT = REPORTS_DIR / "report.html"


def _load_stats() -> list[dict[str, str]]:
    if not STATS_CSV.exists():
        pytest.fail(f"Locust stats file not found: {STATS_CSV}")
    with STATS_CSV.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@allure.feature("Load Testing SLA")
@allure.story("Overall SLA")
def test_overall_sla():
    rows = _load_stats()
    agg = next((r for r in rows if r["Name"] == "Aggregated"), None)
    assert agg is not None, "Aggregated row missing in stats_stats.csv"

    requests = int(agg["Request Count"])
    failures = int(agg["Failure Count"])
    p95 = float(agg["95%"])
    rps = float(agg["Requests/s"])
    error_rate = failures / requests if requests > 0 else 1.0

    with allure.step("Attach summary metrics & Locust HTML report"):
        summary = (
            f"Requests: {requests}\n"
            f"Failures: {failures} ({error_rate:.2%})\n"
            f"RPS: {rps:.2f}\n"
            f"p95: {p95:.1f} ms (threshold: {settings.p95_threshold_ms} ms)\n"
        )
        allure.attach(summary, name="Overall Summary", attachment_type=allure.attachment_type.TEXT)
        if HTML_REPORT.exists():
            allure.attach.file(
                str(HTML_REPORT),
                name="Locust HTML Report",
                attachment_type=allure.attachment_type.HTML,
            )

    with allure.step(f"Verify requests > 0 (actual: {requests})"):
        assert requests > 0, "No requests were executed"

    with allure.step(f"Verify error rate < {settings.max_error_rate:.2%} (actual: {error_rate:.2%})"):
        assert error_rate < settings.max_error_rate, (
            f"Error rate {error_rate:.2%} >= {settings.max_error_rate:.2%}"
        )

    with allure.step(f"Verify p95 <= {settings.p95_threshold_ms} ms (actual: {p95:.1f} ms)"):
        assert p95 <= settings.p95_threshold_ms, (
            f"p95 {p95:.1f}ms > {settings.p95_threshold_ms:.1f}ms"
        )


@allure.feature("Load Testing SLA")
@allure.story("Per-Endpoint SLA")
@pytest.mark.parametrize(
    "endpoint_name",
    ["GET /catalog/countries", "GET /catalog/currencies", "GET /search"],
)
def test_endpoint_sla(endpoint_name: str):
    rows = _load_stats()
    row = next((r for r in rows if r["Name"] == endpoint_name), None)
    assert row is not None, f"Endpoint '{endpoint_name}' not found in stats_stats.csv"

    requests = int(row["Request Count"])
    failures = int(row["Failure Count"])
    p95 = float(row["95%"])
    median = float(row["50%"])
    error_rate = failures / requests if requests > 0 else 1.0

    with allure.step("Attach endpoint metrics"):
        details = (
            f"Endpoint: {endpoint_name}\n"
            f"Requests: {requests}\n"
            f"Failures: {failures} ({error_rate:.2%})\n"
            f"Median (p50): {median:.1f} ms\n"
            f"p95: {p95:.1f} ms\n"
        )
        allure.attach(details, name=endpoint_name, attachment_type=allure.attachment_type.TEXT)

    assert requests > 0, f"No requests for {endpoint_name}"
    assert error_rate < settings.max_error_rate, (
        f"{endpoint_name}: error rate {error_rate:.2%} >= {settings.max_error_rate:.2%}"
    )
    assert p95 <= settings.p95_threshold_ms, (
        f"{endpoint_name}: p95 {p95:.1f}ms > {settings.p95_threshold_ms:.1f}ms"
    )