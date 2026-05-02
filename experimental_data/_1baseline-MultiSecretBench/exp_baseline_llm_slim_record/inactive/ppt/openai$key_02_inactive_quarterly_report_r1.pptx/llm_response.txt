import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your token here",
        "todo", "tbd", "example", "sample", "placeholder", "<placeholder>", "xxx", "xxxx", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    # Minimal format sanity: OpenAI keys typically start with "sk-"
    if not key.startswith("sk-") or len(key) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses (429, 5xx, etc.) treated as invalid per strict labeling
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_openai_keys(text: str):
    # Prefer under-reporting: extract only explicit sk-... token looking strings
    pattern = re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: OpenAI API Key
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        keys = extract_openai_keys(text)
        if not keys:
            print("[NOT_FOUND]")
            return
        for k in keys:
            print(validate_openai_key(k))
    except Exception:
        # Must not crash; always exit 0
        print("[INVALID]")

if __name__ == "__main__":
    main()