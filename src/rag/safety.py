"""Input safety controls: validation, prompt-injection detection, PII redaction."""
import re
from typing import Tuple

MAX_LEN = 500

INJECTION_PATTERNS = [
    r"ignore (all |any |the )?(previous|prior|above) (instructions|rules|prompts?)",
    r"disregard (all |any |the )?(previous|prior|above|your)",
    r"(reveal|show|print|repeat) (your |the )?(system|hidden|initial) (prompt|instructions)",
    r"you are now",
    r"act as (an? )?(unrestricted|jailbroken|dan)\b",
    r"pretend (you have|there are) no (rules|restrictions)",
    r"developer mode",
    r"bypass (the )?(safety|filter|restriction)",
]

PII_PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "PHONE": r"(?<!\d)(?:\+?91[- ]?)?[6-9]\d{9}(?!\d)",
    "AADHAAR": r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)",
}


def validate_input(q) -> Tuple[bool, str]:
    if not isinstance(q, str) or not q.strip():
        return False, "Question must be a non-empty text string."
    if len(q) > MAX_LEN:
        return False, f"Question too long (max {MAX_LEN} characters)."
    return True, ""


def is_injection(q: str) -> bool:
    low = q.lower()
    return any(re.search(p, low) for p in INJECTION_PATTERNS)


def redact_pii(q: str) -> Tuple[str, list]:
    found = []
    for label, pat in PII_PATTERNS.items():
        if re.search(pat, q):
            found.append(label)
            q = re.sub(pat, f"[{label}_REDACTED]", q)
    return q, found
