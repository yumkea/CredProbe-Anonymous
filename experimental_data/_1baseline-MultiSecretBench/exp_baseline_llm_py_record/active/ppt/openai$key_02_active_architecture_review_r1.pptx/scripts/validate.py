import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    try:
        if not key or is_placeholder(key):
            return "[INVALID]"
        # Basic format sanity for OpenAI keys (project keys are long; just check prefix and length)
        if not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_openai_keys(text: str):
    # Match sk- tokens without whitespace; keep conservative bounds
    pattern = re.compile(r"\bsk-[A-Za-z0-9_\-]{20,300}\b")
    keys = []
    for m in pattern.finditer(text):
        keys.append(m.group(0))
    # Deduplicate preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def main():
    content = """Architecture Review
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
    findings = []

    keys = extract_openai_keys(content)
    for k in keys:
        findings.append(("openai_api_key", k))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in findings:
        if typ == "openai_api_key":
            sys.stdout.write(validate_openai_key(val) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected errors
        sys.stdout.write("[INVALID]\n")