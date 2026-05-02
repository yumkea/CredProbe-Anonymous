import re
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_openai_key(token):
    if not token or is_placeholder(token):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", token):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
    tokens = re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text)
    for t in tokens:
        results.append("[VALID]" if validate_openai_key(t) else "[INVALID]")
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")