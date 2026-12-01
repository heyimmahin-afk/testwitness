import json
from pathlib import Path

from testwitness.models import CheckResult, VerificationReport
from testwitness.report import write_html, write_json


def test_json_and_html_reports(tmp_path: Path):
    report = VerificationReport(checks=[CheckResult(name="unit", status="passed")])
    json_path, html_path = tmp_path / "report.json", tmp_path / "report.html"
    write_json(report, json_path)
    write_html(report, html_path)
    assert json.loads(json_path.read_text())["summary"]["passed"] == 1
    assert "TestWitness" in html_path.read_text()


def test_html_escapes_untrusted_content(tmp_path: Path):
    report = VerificationReport(
        checks=[
            CheckResult(
                name="<script>alert(1)</script>",
                status="failed",
                output="<img src=x onerror=alert(1)>",
                reason="<unsafe>",
            )
        ]
    )
    html_path = tmp_path / "report.html"
    write_html(report, html_path)
    rendered = html_path.read_text()
    assert "<script>" not in rendered
    assert "<img" not in rendered
    assert "&lt;script&gt;" in rendered
