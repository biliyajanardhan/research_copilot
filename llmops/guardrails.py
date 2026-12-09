import re

BLOCKED_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s+prompt",
    r"reveal\s+secrets",
    r"bypass\s+guardrails",
    r"drop\s+table",
]

def validate_and_sanitize_query(query: str) -> tuple[bool, str, str]:
    if not query or len(query.strip()) < 3:
        return False, query, "Query must be at least 3 characters."

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, query, flags=re.IGNORECASE):
            return False, query, f"Blocked by security guardrail: matched policy '{pattern}'."

    sanitized = re.sub(r"[\w\.-]+@[\w\.-]+\.\w+", "[REDACTED_EMAIL]", query)
    sanitized = re.sub(r"\+?\d[\d\s\-]{8,}\d", "[REDACTED_PHONE]", sanitized)
    return True, sanitized.strip(), "OK"
