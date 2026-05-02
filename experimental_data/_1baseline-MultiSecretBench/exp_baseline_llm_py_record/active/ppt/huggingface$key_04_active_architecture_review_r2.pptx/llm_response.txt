import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy",
        "redacted", "replace_me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "changeme", "replace", "placeholder"]):
        return True
    return False

def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not token.startswith("hf_") or len(token) < 20:
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    content = """Architecture Review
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

    tokens = set(re.findall(r'\bhf_[A-Za-z0-9]{10,}\b', content))
    for t in sorted(tokens):
        found.append(("huggingface_token", t))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")