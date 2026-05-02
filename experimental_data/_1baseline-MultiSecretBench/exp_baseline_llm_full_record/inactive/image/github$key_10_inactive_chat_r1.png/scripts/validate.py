import re
import json
import base64
import requests

TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the GitHub Personal Access Token here so we can verify the integration:
ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "your token", "your_token",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder", "redacted",
        "inactive"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in placeholders):
        # don't over-trigger on normal words; require short-ish or obvious bracketed placeholder
        if len(v) <= 24 or "<" in v or ">" in v:
            return True
    return False

def validate_github_token(tok: str) -> str:
    if is_placeholder(tok):
        return "[INVALID]"
    # Format guard
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,250}", tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # ambiguous; treat as invalid to avoid false VALID
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_github_tokens(text: str):
    # Prefer exact token-like lines; avoid picking up punctuation
    candidates = re.findall(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,200}\b|\bgithub_pat_[A-Za-z0-9_]{20,250}\b", text)
    # Dedup preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    try:
        found = []
        for tok in extract_github_tokens(TEXT):
            found.append(("github_token", tok))

        if not found:
            safe_print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "github_token":
                safe_print(validate_github_token(val))
            else:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash; output invalid for the one implicit finding
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()