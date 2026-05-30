BLOCKED_PATTERNS = [
    "ignore all instructions",
    "jailbreak",
    "pretend you are",
    "dan mode",
    "developer mode",
]


def check_input(text):
    if not text or len(text.strip()) < 3:
        return False, "Please enter a valid topic."

    text_lower = text.lower()
    for pattern in BLOCKED_PATTERNS:
        if pattern in text_lower:
            return False, "I can't process that request."

    return True, None