"""Mask personal data before text leaves this machine. Self-check: python src/pii.py"""
import re


def _luhn(number):
    digits = [int(c) for c in number if c.isdigit()][::-1]
    return sum(d if i % 2 == 0 else sum(divmod(d * 2, 10)) for i, d in enumerate(digits)) % 10 == 0


def _card(match):
    return "[CARD]" if _luhn(match[0]) else "[NUMBER]"


# Order matters: specific patterns run before the general "long number" ones.
# ponytail: pattern matching only. Postal addresses and names without a "my name is" cue get through;
# use an NER tool (e.g. Microsoft Presidio) if real customer data needs that.
PATTERNS = [
    (r"[\w.+-]+@[A-Za-z](?:[\w.-]*\w)?", "[EMAIL_OR_UPI]"),  # domain starts with a letter, so Ravi@123 is not one
    (r"(?i)\b(otp|cvv|cvc|pin(?: ?code)?)\b(\s*(?:is|hai|:|=|-)?\s*)\d{3,8}\b", r"\1\2[SECRET]"),
    (r"(?i)\b(password|passwd|pwd)\b(\s*[:=]\s*)\S+", r"\1\2[SECRET]"),
    (r"(?i)\b(password|passwd|pwd)\b(\s+(?:is\s+|hai\s+)?)(?=\S*[\d@#$!%^&*])\S{4,}", r"\1\2[SECRET]"),
    (r"(?i)\b(exp(?:iry|ires)?|valid(?: till| thru)?)\b(\W{0,3})\d{1,2}/\d{2,4}", r"\1\2[EXPIRY]"),
    (r"\b\d(?:[ -]?\d){12,18}\b", _card),
    (r"\b\d{4}[ -]\d{4}[ -]\d{4}\b", "[AADHAAR]"),
    (r"(?i)\b[A-Z]{5}\d{4}[A-Z]\b", "[PAN]"),
    (r"(?i)\b[A-Z]{4}0[A-Z0-9]{6}\b", "[IFSC]"),
    (r"(?i)\b[A-Z]\d{7}\b", "[PASSPORT]"),
    (r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "[IP]"),
    (r"\b\d{1,2}[/-]\d{1,2}[/-](?:19|20)\d{2}\b", "[DATE]"),
    (r"\+?\b\d(?:[ -]?\d){8,}\b", "[NUMBER]"),  # phone, account, Aadhaar written without spaces
    (r"\b(?=[A-Za-z]*\d)(?=\d*[A-Za-z])[A-Za-z\d]{10,}\b", "[ID]"),
    (r"\b((?i:my name is|mera naa?m|name\s*[:=]))(\s+)"
     r"(?!(?i:wrong|galat|incorrect|change|not)\b)[A-Za-z]+(?: [A-Z][a-z]+)?", r"\1\2[NAME]"),
]


def mask(text):
    for pattern, replacement in PATTERNS:
        text = re.sub(pattern, replacement, text)
    return text


if __name__ == "__main__":
    CASES = {
        "mail a.b@gmail.com now.": "mail [EMAIL_OR_UPI] now.",
        "pay to ravi@okaxis": "pay to [EMAIL_OR_UPI]",
        "card 4111 1111 1111 1111 cvv 123 expiry 08/27": "card [CARD] cvv [SECRET] expiry [EXPIRY]",
        "aadhaar 2345 6789 0123": "aadhaar [AADHAAR]",
        "PAN ABCDE1234F, IFSC HDFC0001234": "PAN [PAN], IFSC [IFSC]",
        "passport K1234567": "passport [PASSPORT]",
        "call +91 98765 43210": "call [NUMBER]",
        "my OTP is 482913": "my OTP is [SECRET]",
        "password: hunter": "password: [SECRET]",
        "password is Ravi@123": "password is [SECRET]",
        "pin code 560001": "pin code [SECRET]",
        "dob 12/05/2001, ip 192.168.1.10": "dob [DATE], ip [IP]",
        "txn T2401AB99812": "txn [ID]",
        "My name is Ravi Kumar and": "My name is [NAME] and",
        "mera naam Asha hai": "mera naam [NAME] hai",
        # must stay as they are
        "otp nahi aa raha": "otp nahi aa raha",
        "password reset email not coming": "password reset email not coming",
        "EMI on 1499 course, bought 3 days ago": "EMI on 1499 course, bought 3 days ago",
        "mera naam galat hai certificate pe": "mera naam galat hai certificate pe",
    }
    for text, expected in CASES.items():
        assert mask(text) == expected, f"{text!r} -> {mask(text)!r}"
    print(f"pii self-check: PASS ({len(CASES)} cases)")
