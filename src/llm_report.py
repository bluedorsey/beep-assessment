#!/usr/bin/env python3
"""Make real Gemini calls, then report (1) model accuracy on the golden dataset and (2) exact cost.

  python src/llm_report.py              # 40 tagging calls (spread over intents) + 10 draft calls
  python src/llm_report.py --limit 200  # whole golden dataset
Writes output/llm_report.md. Needs GEMINI_API_KEY (environment or .env).
"""
import argparse
import collections
import itertools
from datetime import date
from pathlib import Path

import llm
from pii import mask
from rules import INTENTS, rule_tag
from tag_inbox import DRAFT_IDS, read_csv

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "llm_report.md"

# USD per 1M tokens, paid tier, from https://ai.google.dev/gemini-api/docs/pricing (checked 2026-12-07).
PRICE_IN, PRICE_CACHED, PRICE_OUT = 0.30, 0.03, 2.50  # output includes thinking tokens; batch is half


def tokens(usage):
    cached = usage.get("cachedContentTokenCount", 0)
    thinking = usage.get("thoughtsTokenCount", 0)
    return {"input": usage.get("promptTokenCount", 0), "cached": cached, "thinking": thinking,
            "output": usage.get("candidatesTokenCount", 0) + thinking}


def cost(t):
    return ((t["input"] - t["cached"]) * PRICE_IN + t["cached"] * PRICE_CACHED + t["output"] * PRICE_OUT) / 1e6


def balanced(gold, limit):
    """Take messages one intent at a time, so a small sample still covers all 8."""
    groups = [[g for g in gold if g["intent"] == k] for k in INTENTS]
    mixed = (g for tier in itertools.zip_longest(*groups) for g in tier if g)
    return list(itertools.islice(mixed, limit))


def call(kind, message_id, func, calls):
    """Run one LLM function; record its billed tokens even if the answer is rejected."""
    before = len(llm.USAGE)
    try:
        result, error = func(), ""
    except Exception as e:
        result, error = None, str(e)
        print(f"{message_id} {kind}: {error}")
    for usage in llm.USAGE[before:]:
        calls.append({"kind": kind, "id": message_id, **tokens(usage)})
    return result, error


def average(calls, kind):
    picked = [c for c in calls if c["kind"] == kind]
    if not picked:
        return None
    avg = {k: sum(c[k] for c in picked) / len(picked) for k in ("input", "cached", "thinking", "output")}
    return {**avg, "n": len(picked), "cost": sum(map(cost, picked)) / len(picked)}


def accuracy_section(sample, predictions, gold):
    scored = [(g, predictions[g["message_id"]]) for g in sample if predictions.get(g["message_id"])]
    right = sum(g["intent"] == p for g, p in scored)
    rules_right = sum(rule_tag(g["message_text"]) == g["intent"] for g in gold)
    lines = ["## Model eval on the golden dataset", "",
             f"- Gemini alone: **{right}/{len(scored)} = {right / len(scored):.1%}**"
             f" ({len(sample) - len(scored)} calls failed and are not scored)",
             f"- Keyword rules alone, all {len(gold)} messages: {rules_right}/{len(gold)} = {rules_right / len(gold):.1%}."
             " The rules were written for these messages, so this does not show how they do on new ones.",
             "", "| intent | recall | precision |", "|---|---|---|"]
    for k in INTENTS:
        actual = [p for g, p in scored if g["intent"] == k]
        guessed = [g["intent"] for g, p in scored if p == k]
        recall = f"{actual.count(k)}/{len(actual)}" if actual else "-"
        precision = f"{guessed.count(k)}/{len(guessed)}" if guessed else "-"
        lines.append(f"| {k} | {recall} | {precision} |")
    wrong = [(g, p) for g, p in scored if g["intent"] != p]
    lines += ["", f"### Mistakes ({len(wrong)})", ""]
    lines += [f"- {g['message_id']} \"{mask(g['message_text'])}\": expected {g['intent']}, got {p}" for g, p in wrong]
    return lines


def cost_section(calls, gold, drafted_ok, drafted_total):
    tag, draft = average(calls, "tag"), average(calls, "draft")
    lines = ["## Cost, from the token counts Gemini returned", "",
             f"Prices per 1M tokens: input ${PRICE_IN}, cached input ${PRICE_CACHED}, "
             f"output incl. thinking ${PRICE_OUT}.", "",
             "| call type | calls | avg input | avg output | of which thinking | avg cost per call |",
             "|---|---|---|---|---|---|"]
    for name, a in (("tag", tag), ("draft", draft)):
        if a:
            lines.append(f"| {name} | {a['n']} | {a['input']:.1f} | {a['output']:.1f} | {a['thinking']:.1f}"
                         f" | ${a['cost']:.8f} |")
    lines += ["", "Formula per call: ((input - cached) x in + cached x cached_price + output x out) / 1,000,000",
              f"", f"Drafts passing the guardrails: {drafted_ok}/{drafted_total}"]
    if tag and draft:
        total = len(gold)
        unmatched = sum(rule_tag(g["message_text"]) is None for g in gold)
        scenarios = [
            (f"This project as built ({unmatched} unmatched tags + {len(DRAFT_IDS)} drafts)", unmatched, len(DRAFT_IDS)),
            (f"All {total} tagged by Gemini + {len(DRAFT_IDS)} drafts", total, len(DRAFT_IDS)),
            ("1,000 messages, tagging only", 1000, 0),
            ("1,000 messages, tag and draft every one", 1000, 1000),
        ]
        lines += ["", "### Projection (average cost x number of calls)", "",
                  "| scenario | calculation | standard | batch |", "|---|---|---|---|"]
        for name, tags, drafts in scenarios:
            usd = tags * tag["cost"] + drafts * draft["cost"]
            lines.append(f"| {name} | {tags} x ${tag['cost']:.8f} + {drafts} x ${draft['cost']:.8f}"
                         f" | ${usd:.6f} | ${usd / 2:.6f} |")
    lines += ["", f"Spent making this report: ${sum(map(cost, calls)):.6f} at paid-tier prices.",
              "", "### Every call", "", "| id | type | input | output | thinking | cost |", "|---|---|---|---|---|---|"]
    lines += [f"| {c['id']} | {c['kind']} | {c['input']} | {c['output']} | {c['thinking']} | ${cost(c):.8f} |"
              for c in calls]
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=40, help="golden messages to send for tagging")
    a = ap.parse_args()
    if not llm.api_key():
        raise SystemExit("GEMINI_API_KEY is not set. Put GEMINI_API_KEY=your-key in .env and run again.")

    gold = read_csv(ROOT / "data" / "golden_dataset" / "classified_support_messages.csv")
    policy = (ROOT / "data" / "raw" / "reply_policy.txt").read_text(encoding="utf-8")
    sample = balanced(gold, a.limit)
    calls, predictions = [], {}
    for g in sample:
        predictions[g["message_id"]], error = call(
            "tag", g["message_id"], lambda: llm.llm_tag(g["message_text"]), calls)
        if error and not calls:
            raise SystemExit("First call failed, stopping. No report written.")

    drafted_ok = 0
    to_draft = [g for g in gold if g["message_id"] in DRAFT_IDS]
    for g in to_draft:
        _, error = call("draft", g["message_id"],
                        lambda: llm.llm_draft(g["message_text"], g["intent"], policy), calls)
        drafted_ok += not error

    if not any(predictions.values()):
        raise SystemExit("No tagging call succeeded. No report written.")
    lines = [f"# Gemini report: {llm.MODEL}, {date.today()}", ""]
    lines += accuracy_section(sample, predictions, gold) + [""]
    lines += cost_section(calls, gold, drafted_ok, len(to_draft))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(calls)} billed calls)")


if __name__ == "__main__":
    main()
