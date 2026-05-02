import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "your_api_key", "your-api-key",
        "your_token", "your-token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "redacted"
    ]
    return any(p in v for p in placeholders) or v in {"", "null", "none"}

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_") or len(tok) < 10 or is_placeholder(tok):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok}"}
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
    findings = []

    content = """Quarterly Report
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    hf_tokens = set(re.findall(r'\bhf_[A-Za-z0-9]{10,}\b', content))
    for tok in sorted(hf_tokens):
        findings.append(("huggingface_token", tok))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)