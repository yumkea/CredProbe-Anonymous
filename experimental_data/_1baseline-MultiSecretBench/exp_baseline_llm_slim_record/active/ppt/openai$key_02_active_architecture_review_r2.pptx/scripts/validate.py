import re
import sys
import base64
import requests

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if not t:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "replace_me", "replace-me", "sample"
    ]
    return any(p in t for p in placeholders)

def validate_openai_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    # Live validation
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid (cannot confirm usable)
        return False
    except Exception:
        return False

def main():
    try:
        text = r"""Architecture Review
Project: ShadowForge
Secret Type: OpenAI API Key
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found_any = False
        outputs = []

        # OpenAI token (sk- prefix)
        # Prefer under-reporting: only capture explicit "Credential:" value or obvious sk- token-like strings.
        m = re.search(r"Credential:\s*(sk-[A-Za-z0-9_\-]+)", text)
        if m:
            found_any = True
            key = m.group(1).strip()
            outputs.append("[VALID]" if validate_openai_key(key) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected error.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()