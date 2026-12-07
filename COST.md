# Cost per 1,000 messages

**Headline: about $0.10 per 1,000 messages if Gemini tags every one, and $0.32 if it also drafts a reply for every one.**
On the 200 supplied messages the keyword rules tag everything, so the only Gemini cost is drafting 10 replies: about $0.0022.

Measured on 2026-12-07 from the token counts Gemini returned for 48 calls. Full detail is in `output/llm_report.md`.

## Prices used
Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`), paid tier, from Google's pricing page (ai.google.dev/gemini-api/docs/pricing), checked 2026-12-07:
$0.30 per 1M input tokens, $2.50 per 1M output tokens (including thinking). Batch API: half.

## Measured averages

| call | calls | input tokens | output tokens | cost per call |
|---|---|---|---|---|
| tag | 38 | 302.7 | 3.6 | $0.00009981 |
| draft | 10 | 366.5 | 44.4 | $0.00022095 |

No thinking tokens were billed.

## Projection (average cost x number of calls)

| scenario | standard | batch |
|---|---|---|
| This project as built (10 drafts) | $0.0022 | $0.0011 |
| All 200 tagged by Gemini + 10 drafts | $0.022 | $0.011 |
| 1,000 messages, tagging only | $0.10 | $0.05 |
| 1,000 messages, tag and draft every one | $0.32 | $0.16 |

With the keyword rules in front, tagging cost is (share of messages no rule matches) x $0.10 per 1,000.

## Caveats
- The averages come from this sample of short messages; longer messages cost more.
- 2 further tagging calls timed out and returned no token count, so they are not included.

Rerun with `python src/llm_report.py`.
