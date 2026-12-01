"""Serialize reports to JSON and a self-contained HTML summary."""
from __future__ import annotations

import html
import json
from pathlib import Path

from .models import VerificationReport


def write_json(report: VerificationReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report.to_dict(), indent=2) + "\n", encoding="utf-8")


def write_html(report: VerificationReport, path: Path) -> None:
    data = report.to_dict()
    rows = "".join(
        f"<tr><td>{html.escape(check['name'])}</td>"
        f"<td class='{html.escape(check['status'])}'>{html.escape(check['status'].upper())}</td>"
        f"<td>{html.escape(check.get('reason') or '')}</td>"
        f"<td><pre>{html.escape(check.get('output') or '')}</pre></td></tr>"
        for check in data["checks"]
    )
    files = "".join(
        f"<li><code>{html.escape(item['path'])}</code> "
        f"<small>{html.escape(item['status'])}</small></li>"
        for item in data["changed_files"]
    )
    counts = " · ".join(f"{key}: {value}" for key, value in data["summary"].items())
    warnings = "".join(f"<li>{html.escape(warning)}</li>" for warning in data["warnings"])
    doc = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>TestWitness report</title>
<style>
body{{font:15px system-ui;max-width:1100px;margin:40px auto;padding:0 20px;background:#101411;color:#e9eee9}}
h1{{color:#b7ff72}}.passed{{color:#8be28b}}.failed{{color:#ff7777}}
.skipped,.not_run,.unknown{{color:#f1c66d}}table{{width:100%;border-collapse:collapse}}
td,th{{padding:12px;border-bottom:1px solid #344238;text-align:left;vertical-align:top}}
pre{{white-space:pre-wrap;max-width:520px;max-height:180px;overflow:auto}}
code{{color:#b7ff72}}.muted{{color:#aab5aa}}
</style>
<h1>TestWitness</h1>
<p class="muted">Verification evidence · {html.escape(data["created_at"])}</p>
<h2>{html.escape(counts)}</h2>
<h2>Warnings</h2><ul>{warnings}</ul>
<h2>Changed files</h2><ul>{files}</ul>
<h2>Checks</h2>
<table><thead><tr><th>Check</th><th>Status</th><th>Reason</th><th>Output excerpt</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="muted">A passing check is evidence about that check only; it is not proof that the software is correct.</p>
</html>"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf-8")
