import re
import sys
import base64
import json

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_api_key", "your_key", "your-token", "your_token",
        "yourpassword", "password", "passwd", "example", "todo", "tbd", "xxx", "<placeholder>",
        "placeholder", "sample", "test", "dummy"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_openai_key_live(token: str, timeout: float = 5.0) -> bool:
    try:
        import requests
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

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
        found = []

        # OpenAI keys (sk-... including sk-proj-...)
        for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
            found.append(("openai", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            try:
                if is_placeholder(val) or len(val.strip()) < 20:
                    sys.stdout.write("[INVALID]\n")
                    continue
                if kind == "openai":
                    ok = validate_openai_key_live(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()