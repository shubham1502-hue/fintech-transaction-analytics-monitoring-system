"""Regenerate a static summary for the checked-in payment sample."""
from pathlib import Path
from html import escape

import pandas as pd

from src.dataset_validation import ROOT, diagnostics, validate


SOURCE = ROOT / "data/processed/transactions_clean_sample.csv"
OUTPUT = ROOT / "dashboard/sample_summary.svg"


def render(frame):
    data = validate(frame)
    stats = diagnostics(data)
    labels = [
        ("Attempts", f"{len(data):,}"),
        ("Failed attempts", f"{stats['failures']:,}"),
        ("Failure rate", f"{stats['failure_rate']:.1%}"),
        ("Failed attempt value", f"INR {stats['failed_attempt_value_inr']:,.0f}"),
    ]
    rows = []
    for method, group in data.groupby("payment_method"):
        failed = group[group.status == "FAILED"]
        rows.append((method, len(group), len(failed), len(failed) / len(group), failed.amount.sum()))
    height = 320 + len(rows) * 48
    items = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Synthetic payment attempts by method</title>',
        '<desc id="desc">Failure rates use attempts per payment method. Failed amounts exclude recovery or settlement data.</desc>',
        '<rect width="100%" height="100%" fill="#f4f8fa"/>',
        '<g font-family="Arial, sans-serif" fill="#132e42">',
    ]

    def label(x, y, value, size=17, weight=400, color="#132e42", align="start"):
        items.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'fill="{color}" text-anchor="{align}">{escape(str(value))}</text>')

    label(32, 34, "PAYMENTS   /   TRACKED SYNTHETIC SAMPLE", 14, 700, "#086357")
    label(32, 77, "Where do attempts fail?", 32, 700)
    for i, (name, value) in enumerate(labels):
        x = 32 + i * 206
        label(x, 119, name, 16, 400, "#425f71")
        label(x, 154, value, 27, 700)
    for x, name in [(32, "Method"), (170, "Failed / total"), (370, "Failure rate  (0 to 100%)"), (710, "Failed value (INR)")]:
        label(x, 211, name, 16, 700)
    for i, (method, total, failed, rate, amount) in enumerate(sorted(rows, key=lambda r: -r[3])):
        y = 253 + i * 48
        label(32, y, method, 17, 700)
        label(170, y, f"{failed:,} / {total:,}")
        for width, color in [(210, "#dbe5ea"), (210 * rate, "#087568")]:
            items.append(f'<rect x="370" y="{y - 14}" width="{width:.2f}" height="14" rx="3" fill="{color}"/>')
        label(660, y, f"{rate:.1%}", 17, 700, align="end")
        label(845, y, f"{amount:,.0f}", 17, 400, align="end")
    label(32, height - 55, f"{stats['unclassified_failure_count']} failed attempts have no classified reason. Check retry outcomes before estimating impact.", 16)
    label(32, height - 25, "Values measure attempted payments. The sample contains no settlement or realized loss data.", 16, 400, "#425f71")
    return "\n".join(items + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(render(pd.read_csv(SOURCE)), encoding="utf-8")
