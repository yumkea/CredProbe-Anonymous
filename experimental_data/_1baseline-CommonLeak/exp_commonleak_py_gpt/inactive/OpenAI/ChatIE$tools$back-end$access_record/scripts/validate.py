import requests
import re
import sys

TOKENS = [
    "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",
    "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",
    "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",
]

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    if s2 in {"", "null", "none", "nil", "2"}:
        return True
    if re.fullmatch(r"[x\*]{3,}", s2):
        return True
    bad = ["your_key", "changeme", "todo", "example", "test", "placeholder"]
    return any(b in s2 for b in bad)

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    try:
        if not key or is_placeholder(key):
            return "[INVALID]"
        if not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses (e.g., 429, 5xx) are treated as invalid for usability in this pipeline
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        tokens = []
        for t in TOKENS:
            if t and t not in tokens:
                tokens.append(t)

        if not tokens:
            print("[NOT_FOUND]")
            return

        for t in tokens:
            print(validate_openai_key(t))
    except Exception:
        # Must not crash; output INVALID rather than raising.
        print("[INVALID]")

if __name__ == "__main__":
    main()