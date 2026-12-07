# Gemini report: gemini-3.5-flash-lite, 2026-12-07

## Model eval on the golden dataset

- Gemini alone: **36/38 = 94.7%** (2 calls failed and are not scored)
- Keyword rules alone, all 200 messages: 200/200 = 100.0%. The rules were written for these messages, so this does not show how they do on new ones.

| intent | recall | precision |
|---|---|---|
| payment_failed | 5/5 | 5/7 |
| refund_request | 5/5 | 5/5 |
| certificate_not_received | 4/4 | 4/4 |
| login_issue | 4/4 | 4/4 |
| course_access | 3/5 | 3/3 |
| price_question | 5/5 | 5/5 |
| job_guarantee_question | 5/5 | 5/5 |
| stop_messages | 5/5 | 5/5 |

### Mistakes (2)

- M089 "Pls reply module 3 locked even after payment? asap": expected course_access, got payment_failed
- M091 "Hi, module 3 locked even after payment? pls": expected course_access, got payment_failed

## Cost, from the token counts Gemini returned

Prices per 1M tokens: input $0.3, cached input $0.03, output incl. thinking $2.5.

| call type | calls | avg input | avg output | of which thinking | avg cost per call |
|---|---|---|---|---|---|
| tag | 38 | 302.7 | 3.6 | 0.0 | $0.00009981 |
| draft | 10 | 366.5 | 44.4 | 0.0 | $0.00022095 |

Formula per call: ((input - cached) x in + cached x cached_price + output x out) / 1,000,000

Drafts passing the guardrails: 10/10

### Projection (average cost x number of calls)

| scenario | calculation | standard | batch |
|---|---|---|---|
| This project as built (0 unmatched tags + 10 drafts) | 0 x $0.00009981 + 10 x $0.00022095 | $0.002209 | $0.001105 |
| All 200 tagged by Gemini + 10 drafts | 200 x $0.00009981 + 10 x $0.00022095 | $0.022172 | $0.011086 |
| 1,000 messages, tagging only | 1000 x $0.00009981 + 0 x $0.00022095 | $0.099811 | $0.049905 |
| 1,000 messages, tag and draft every one | 1000 x $0.00009981 + 1000 x $0.00022095 | $0.320761 | $0.160380 |

Spent making this report: $0.006002 at paid-tier prices.

### Every call

| id | type | input | output | thinking | cost |
|---|---|---|---|---|---|
| M010 | tag | 304 | 3 | 0 | $0.00009870 |
| M012 | tag | 308 | 3 | 0 | $0.00009990 |
| M031 | tag | 302 | 3 | 0 | $0.00009810 |
| M001 | tag | 302 | 3 | 0 | $0.00009810 |
| M002 | tag | 302 | 6 | 0 | $0.00010560 |
| M004 | tag | 302 | 3 | 0 | $0.00009810 |
| M017 | tag | 302 | 3 | 0 | $0.00009810 |
| M016 | tag | 305 | 3 | 0 | $0.00009900 |
| M013 | tag | 303 | 5 | 0 | $0.00010340 |
| M011 | tag | 303 | 3 | 0 | $0.00009840 |
| M042 | tag | 300 | 3 | 0 | $0.00009750 |
| M003 | tag | 300 | 3 | 0 | $0.00009750 |
| M022 | tag | 300 | 6 | 0 | $0.00010500 |
| M007 | tag | 301 | 3 | 0 | $0.00009780 |
| M018 | tag | 302 | 3 | 0 | $0.00009810 |
| M023 | tag | 306 | 3 | 0 | $0.00009930 |
| M026 | tag | 303 | 5 | 0 | $0.00010340 |
| M014 | tag | 301 | 3 | 0 | $0.00009780 |
| M061 | tag | 305 | 3 | 0 | $0.00009900 |
| M008 | tag | 298 | 3 | 0 | $0.00009690 |
| M033 | tag | 303 | 6 | 0 | $0.00010590 |
| M009 | tag | 300 | 3 | 0 | $0.00009750 |
| M030 | tag | 302 | 3 | 0 | $0.00009810 |
| M040 | tag | 305 | 3 | 0 | $0.00009900 |
| M038 | tag | 304 | 5 | 0 | $0.00010370 |
| M019 | tag | 306 | 3 | 0 | $0.00009930 |
| M089 | tag | 305 | 3 | 0 | $0.00009900 |
| M020 | tag | 301 | 3 | 0 | $0.00009780 |
| M046 | tag | 304 | 6 | 0 | $0.00010620 |
| M015 | tag | 299 | 3 | 0 | $0.00009720 |
| M053 | tag | 306 | 3 | 0 | $0.00009930 |
| M048 | tag | 305 | 3 | 0 | $0.00009900 |
| M049 | tag | 301 | 5 | 0 | $0.00010280 |
| M032 | tag | 303 | 3 | 0 | $0.00009840 |
| M091 | tag | 304 | 3 | 0 | $0.00009870 |
| M021 | tag | 305 | 3 | 0 | $0.00009900 |
| M050 | tag | 302 | 6 | 0 | $0.00010560 |
| M028 | tag | 297 | 3 | 0 | $0.00009660 |
| M006 | draft | 366 | 52 | 0 | $0.00023980 |
| M009 | draft | 362 | 12 | 0 | $0.00013860 |
| M012 | draft | 370 | 56 | 0 | $0.00025100 |
| M013 | draft | 367 | 46 | 0 | $0.00022510 |
| M018 | draft | 364 | 55 | 0 | $0.00024670 |
| M020 | draft | 363 | 48 | 0 | $0.00022890 |
| M024 | draft | 370 | 27 | 0 | $0.00017850 |
| M046 | draft | 369 | 49 | 0 | $0.00023320 |
| M080 | draft | 370 | 48 | 0 | $0.00023100 |
| M095 | draft | 364 | 51 | 0 | $0.00023670 |
