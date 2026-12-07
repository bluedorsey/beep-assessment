#!/usr/bin/env python3
"""Build the delivery CSV (import it into Google Sheets): python src/make_delivery.py"""
import csv
import json
from pathlib import Path

from evals import COLUMNS, check_output
from tag_inbox import DRAFT_IDS, add_drafts, read_csv, tag_all

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "delivery.csv"


def main():
    rows = read_csv(ROOT / "data" / "raw" / "support_messages_200.csv")
    policy = (ROOT / "data" / "raw" / "reply_policy.txt").read_text(encoding="utf-8")
    drafts = json.loads((ROOT / "output" / "drafts.json").read_text(encoding="utf-8"))
    out, _ = tag_all(rows)
    add_drafts(rows, out, lambda mid, text, intent: drafts[mid])
    if problems := check_output(out, rows, policy):
        raise SystemExit("delivery NOT written:\n" + "\n".join(problems))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows(out)
    print(f"wrote {OUT}: {len(out)} rows, {len(DRAFT_IDS)} drafts, {len(out) - len(DRAFT_IDS)} empty")


if __name__ == "__main__":
    main()
