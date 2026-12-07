# Cost per 1,000 messages

**Headline: about $0.11 per 1,000 messages if Gemini tags every one, and $0.34 if it also drafts a reply for every one.**
On the 200 supplied messages the keyword rules tag everything, so the only Gemini cost is drafting 10 replies: about $0.0023.

Measured on 2026-12-07 from the token counts Gemini returned for 210 calls. Full detail is in `output/llm_report.md`.

## Prices used
Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`), paid tier, from Google's pricing page (ai.google.dev/gemini-api/docs/pricing), checked 2026-12-07:
$0.30 per 1M input tokens, $2.50 per 1M output tokens (including thinking). Batch API: half.

## Measured averages

| call | calls | input tokens | output tokens | cost per call |
|---|---|---|---|---|
| tag | 200 | 338.6 | 3.6 | $0.00011055 |
| draft | 10 | 366.5 | 49.2 | $0.00023295 |

No thinking tokens were billed.

## Projection (average cost x number of calls)

| scenario | standard | batch |
|---|---|---|
| This project as built (10 drafts) | $0.0023 | $0.0012 |
| All 200 tagged by Gemini + 10 drafts | $0.024 | $0.012 |
| 1,000 messages, tagging only | $0.11 | $0.055 |
| 1,000 messages, tag and draft every one | $0.34 | $0.17 |

With the keyword rules in front, tagging cost is (share of messages no rule matches) x $0.11 per 1,000.

## Caveats
- The averages come from these short messages; longer messages cost more.

Rerun with `python src/llm_report.py --limit 200`.
