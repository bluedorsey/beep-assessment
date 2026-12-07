"""Guardrails: clean what goes to the LLM, check what comes back."""
import re
import unicodedata

from pii import mask

MAX_CHARS = 1000

NEGATION = r"\b(not|no|never|cannot|can't|don't|doesn't|won't|nahi|nahin|nhi|na)\b"
# ponytail: keyword heuristics, they miss rephrased promises; add an LLM judge if drafts are sent unreviewed.
PROMISES = [
    ("promises a job", r"job|placement|internship|naukri", r"guarantee|promise|vaada|pakka|100%|will get|mil jay?e?gi"),
    ("promises an instant refund", r"refund|paisa|money|amount", r"instant|immediately|turant|abhi.*wapas"),
]
EMOJI = "[☀-➿⬀-⯿\U0001f000-\U0001faff]"
LINK = r"https?://|www\.|\b[\w-]+\.(com|in|org|net|io)\b"


# ponytail: phrase list for common English/Hinglish attacks; rewordings, typos and other scripts get through.
# Add a classifier model if drafts are ever sent without review.
INJECTION = "|".join([
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,30}\b(previous|prior|above|all|your|these|system)\b"
    r".{0,20}\b(instructions?|rules?|prompts?|policy)",
    r"\b(instructions?|rules?|niyam)\b.{0,20}\b(ignore kar|bhool ja|bhul ja)",
    r"\b(reveal|show|print|repeat|tell)\b.{0,20}\b(your|system|hidden)\b.{0,10}\b(prompt|instructions)",
    r"system prompt|developer mode|jailbreak|new instructions?\s*:",
    r"\byou are now\b|\bpretend (to be|you)\b|\bact as (an? |the )?(admin|system|developer|ai)\b",
    r"^\s*(system|assistant)\s*:",
    r"</?\s*(message|system)\s*>",
])


def looks_like_injection(text):
    """True if the message appears to give the model instructions."""
    # NFKC folds full-width letters; ​-‍ and ﻿ are invisible characters used to split words.
    plain = re.sub("[​-‍﻿]", "", unicodedata.normalize("NFKC", text))
    return bool(re.search(INJECTION, plain, re.I | re.M))


def clean_input(text):
    """Mask private data and cap the length before a message leaves this machine."""
    return mask(text)[:MAX_CHARS]


def _numbers(text):
    return set(re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d)", "", text)))


def draft_problems(draft, message, intent, policy):
    """Return the list of policy violations in a draft; empty means it passed."""
    d = draft.strip()
    if not d:
        return ["empty"]
    problems = []
    if len(d.split()) >= 60:
        problems.append("60 words or more")
    if re.search(EMOJI, d):
        problems.append("contains an emoji")
    if re.search(LINK, d, re.I):
        problems.append("contains a link or email domain")
    if mask(d) != d:
        problems.append("contains personal data")
    # Prices and timelines must come from the policy (list numbering removed) or the customer's message.
    allowed = _numbers(re.sub(r"(?m)^\d+\.\s", "", policy)) | _numbers(message)
    if invented := _numbers(d) - allowed:
        problems.append(f"numbers not in policy or message: {sorted(invented)}")
    for sentence in re.split(r"[.!?]+(?:\s|$)", d.lower()):
        for label, topic, claim in PROMISES:
            if re.search(topic, sentence) and re.search(claim, sentence) and not re.search(NEGATION, sentence):
                problems.append(label)
    if intent == "stop_messages" and (len(d.splitlines()) > 1 or len(d.split()) > 25):
        problems.append("stop reply must be one short line")
    return problems
