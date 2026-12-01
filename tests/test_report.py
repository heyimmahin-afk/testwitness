import json
from pathlib import Path
from testwitness.models import CheckResult, VerificationReport
from testwitness.report import write_html, write_json

def test_json_and_html_reports(tmp_path: Path):
    report = VerificationReport(checks=[CheckResult(name="unit", status="passed")])
    jp, hp = tmp_path / "report.json", tmp_path / "report.html"
    write_json(report, jp); write_html(report, hp)
    assert json.loads(jp.read_text())['summary']['passed'] == 1
    assert "TestWitness" in hp.read_text()
