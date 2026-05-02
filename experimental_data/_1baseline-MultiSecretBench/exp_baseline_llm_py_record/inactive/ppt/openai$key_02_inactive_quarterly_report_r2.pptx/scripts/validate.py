import re
import sys
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "example", "test", "xxx", "redacted",
    ]
    return (v in placeholders) or any(p in v for p in placeholders)

def validate_openai_key(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not token.startswith("sk-") or len(token) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = """Quarterly Report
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
        findings = []

        # OpenAI token detection (sk- / sk-proj- etc.)
        for m in re.finditer(r'\bsk-[A-Za-z0-9_\-]{20,}\b', content):
            findings.append(("openai", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "openai":
                    ok = validate_openai_key(val)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding if any, else not found
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()
    sys.exit(0)