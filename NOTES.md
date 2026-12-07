# What broke and what was thrown away

## What broke
- **The policy file was ignored.** The old script asked for it but used a copy of the rules typed into the code. `--llm-drafts` now reads the file.
- **A code patch left a syntax error** in `llm.py` and stopped halfway. The remaining edits were made by hand.
- **PII masking mislabelled a password.** `Ravi@123` was masked as an email. The email pattern now requires the domain to start with a letter.
- **2 of 40 Gemini tagging calls timed out.** They are left out of the accuracy and cost figures. Timeouts are not retried.

## What is still wrong
- Gemini tags "module 3 locked even after payment" as `payment_failed`; the golden label is `course_access` (2 of 38 scored calls).
- The keyword rules score 200/200, but they were written for these messages. They have not been tested on unseen ones.
- Promise detection is keyword-based. A reworded promise, or one in a sentence that also says "no" or "nahi", can get through.
- Masking misses postal addresses and names without a phrase like "my name is".

## What was thrown away
- **Claude Haiku**, replaced by Gemini 3.5 Flash-Lite.
- **Estimated costs**, replaced by costs measured from Gemini's token counts.
- **The delivery script's own checks**, replaced by the shared ones in `evals.py`.

## What was not built
The idea in `Prompt_used/audit_idea.md` asked for more than was built:
- **Confidence-based routing.** Gemini is called only when no keyword rule matches.
- **F1 scores.** The report shows accuracy, precision and recall.
