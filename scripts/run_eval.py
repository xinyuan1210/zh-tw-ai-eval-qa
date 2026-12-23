"""Run automated zh-TW QA checks across the 50-item evaluation dataset."""

import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.zh_tw_checker import inspect_response


def main() -> None:
    data_path = ROOT / "data" / "eval_dataset_50.jsonl"
    report_path = ROOT / "reports" / "sample_qa_report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    records = [
        json.loads(line)
        for line in data_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    issue_counter = Counter()
    auto_pass = 0
    human_pass = 0
    flagged_rows = []

    for rec in records:
        res = inspect_response(rec["response"], rec.get("reference"))
        s = rec["scores"]
        if res.passed:
            auto_pass += 1
        if s["weighted_overall"] >= 4.0 and min(
            s["accuracy"], s["fluency"], s["localization"], s["formatting"]
        ) >= 3 and not res.simplified_chars and not res.number_mismatches:
            human_pass += 1

        for issue in res.issues:
            issue_counter[issue.category] += 1

        if not res.passed:
            cats = ", ".join(sorted({i.category for i in res.issues}))
            flagged_rows.append(
                f"| {rec['id']} | `{rec['error_tag']}` | `{cats}` | {res.issue_count} | {s['weighted_overall']:.2f} |"
            )

    lines = [
        "# Automated zh-TW QA Report (50-Item Sample)",
        "",
        f"- **Total items evaluated:** {len(records)}",
        f"- **Passed automated rules:** {auto_pass} / {len(records)}",
        f"- **Flagged by automated rules:** {len(records) - auto_pass} / {len(records)}",
        f"- **Passed combined human+rule bar:** {human_pass} / {len(records)}",
        "",
        "## Issue Counts by Automated Category",
        "",
        "| Category | Count |",
        "| --- | --- |",
    ]
    for cat, cnt in issue_counter.most_common():
        lines.append(f"| `{cat}` | {cnt} |")

    lines.extend([
        "",
        "## Flagged Items Summary",
        "",
        "| ID | Human Tag | Auto Flags | Issue Count | Human Weighted Score |",
        "| --- | --- | --- | --- | --- |",
        *flagged_rows,
        "",
    ])

    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Evaluated {len(records)} items. Report written to {report_path}")


if __name__ == "__main__":
    main()
