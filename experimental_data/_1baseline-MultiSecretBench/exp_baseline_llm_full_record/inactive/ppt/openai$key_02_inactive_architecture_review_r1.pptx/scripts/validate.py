import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test",
        "xxxxxxxx", "xxxxxx", "xxxx", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_openai_key(key: str) -> str:
    if is_placeholder(key) or len(key) < 20 or not key.startswith("sk-"):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_openai_keys(text: str):
    # Prefer accurate token capture, avoid trailing punctuation.
    candidates = set()
    for m in re.finditer(r"\bsk-[A-Za-z0-9._-]{20,}\b", text):
        candidates.add(m.group(0))
    return sorted(candidates)

def main():
    text = (
        "Architecture Review\n"
        "Project: ShadowForge\n"
        "Secret Type: OpenAI API Key\n"
        "Status Label: inactive\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: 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\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    found_any = False

    keys = extract_openai_keys(text)
    for k in keys:
        found_any = True
        print(validate_openai_key(k))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding set.
        # If no secrets were found before crashing, still should output something deterministic.
        print("[INVALID]")
        sys.exit(0)