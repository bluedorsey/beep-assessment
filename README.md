# Pehla Kadam support inbox tagger

Sorts English and Hinglish WhatsApp support messages into 8 intents and drafts replies for 10 of them, following the company's reply policy. Pehla Kadam is a fictional company.

## How it works

1. **Keyword rules** tag every message they recognise. Free and repeatable.
2. **Gemini 3.5 Flash-Lite** tags only what no rule matches. If the call fails, the message is marked `needs_llm` instead of guessed.
3. **Drafts** come from `output/drafts.json`, or from Gemini with `--llm-drafts`.
4. **Guardrails** mask personal data before a call and check what comes back.

Intents: `payment_failed`, `refund_request`, `certificate_not_received`, `login_issue`, `course_access`, `price_question`, `job_guarantee_question`, `stop_messages`.

## Setup

Needs Python 3.12 or later. There are no packages to install.

For anything that calls Gemini, put your key in `.env` in the project root:

```
GEMINI_API_KEY=your-key
```

`.env` is listed in `.gitignore`. Never put the key in the code.

## Commands

Run these from the project root.

| Command | What it does | Calls Gemini |
|---|---|---|
| `python src/make_delivery.py` | Writes `output/delivery.csv` | Only for messages no rule matches |
| `python src/evals.py` | Checks the delivery file's format and drafts | No |
| `python src/pii.py` | Self-check for personal data masking | No |
| `python src/llm_report.py` | Model accuracy and measured cost, written to `output/llm_report.md` | Yes: 40 tagging and 10 draft calls |
| `python src/llm_report.py --limit 200` | The same on the whole golden dataset | Yes: 200 tagging and 10 draft calls |

To tag any message file:

```
python src/tag_inbox.py data/raw/support_messages_200.csv data/raw/reply_policy.txt --drafts output/drafts.json
```

| Option | Effect |
|---|---|
| `--out FILE` | Output path (default `support_inbox_output.csv`) |
| `--gold data/golden_dataset/classified_support_messages.csv` | Also prints accuracy and per-intent recall |
| `--llm-drafts` | Writes new drafts with Gemini; a rejected or failed draft is left blank |
| `--no-llm` | Never calls Gemini for tagging |

## Delivery

`output/delivery.csv` has the columns `message_id`, `intent`, `draft_reply`: all 200 messages have an intent, 10 have a draft and 190 are empty. To make the Google Sheet, open a blank sheet and use **File → Import → Upload → Replace spreadsheet**.

## Project layout

```
src/
  tag_inbox.py      command line, tagging, drafts, evaluation
  rules.py          intent list and keyword rules
  llm.py            Gemini calls and prompts
  guardrails.py     input cleaning and draft policy checks
  pii.py            personal data masking
  evals.py          output format checks
  make_delivery.py  builds the delivery CSV
  llm_report.py     model eval and cost report
data/raw/           200 messages and the reply policy
data/golden_dataset/  labelled intents for evaluation
output/             drafts, delivery CSV, reports
Prompt_used/        prompts used while building the project
COST.md             cost estimate
```

## Safety

- **Masked before any call:** emails, UPI IDs, card, Aadhaar, PAN, passport, IFSC, phone and account numbers, OTPs, passwords, dates in DD/MM/YYYY form, IP addresses, and names after phrases like "my name is".
- **Prompt injection:** messages matching common injection phrases are not sent to Gemini (tagged `needs_llm` if no rule matches, and given no AI draft). Others are marked as untrusted data. The phrase list misses rewordings, typos and other scripts, and has not been tested against Gemini.
- **Drafts are rejected** for job or instant-refund promises, numbers not in the policy or message, links, emojis, personal data, 60 words or more, or a long STOP reply.

## Results and limits

- The golden labels were AI-assisted. A second AI review of all 200 (2026-12-07) changed none; no independent human check is recorded. The 6 "module 3 locked even after payment" messages are a judgement call (`course_access`).
- The keyword rules match the golden labels on all 200 messages. They were written for these messages, so this does not show how they do on new ones.
- Gemini on its own matched 36 of 38 golden labels (94.7%) on 2026-12-07; 2 more calls timed out. Both misses were "module 3 locked even after payment", tagged `payment_failed` instead of `course_access`.
- Measured cost is about $0.10 per 1,000 messages tagged by Gemini, or $0.32 with a draft for each. See `COST.md`.
- Promise detection is keyword-based and can miss a reworded promise. Read AI drafts before sending them.
- Masking misses postal addresses and names without a cue phrase.
- Politeness and reply language are not checked automatically.
