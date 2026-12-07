"""Intent list and the free keyword rules."""
import re

INTENTS = ["payment_failed", "refund_request", "certificate_not_received", "login_issue",
           "course_access", "price_question", "job_guarantee_question", "stop_messages"]

# Ordered: first match wins. Order resolves overlaps, e.g. "after certificate will companies call me"
# is a job question, "paisa kat gaya but course nahi khula" is a payment problem.
RULES = [
    ("stop_messages", r"\bstop\b|unsubscribe|mat bhejo|remove my number|band karo|don'?t (message|text)"),
    ("job_guarantee_question", r"job|placement|internship|companies call|naukri|hire"),
    ("refund_request", r"refund|return my money|cancel my order|paise? wapas|money back"),
    ("payment_failed", r"payment (failed|pending)|transaction failed|debited|deducted|paisa kat|amount gone|upi"),
    ("certificate_not_received", r"certificate"),
    ("login_issue", r"login|log in|otp|password|logout|user not found|sign ?in"),
    ("price_question", r"price|discount|emi|mehenga|cost|fees?\b|kitne ka|rs\.? ?\d|coupon"),
    ("course_access", r"course|module|video|lesson|audio|locked|khul|access|loading"),
]


def rule_tag(text):
    t = text.lower()
    for intent, pat in RULES:
        if re.search(pat, t):
            return intent
    return None
