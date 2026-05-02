import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "<placeholder>", "placeholder", "todo", "tbd", "xxx", "example", "sample", "test", "dummy"
    ]
    return v in placeholders or any(p in v for p in ["<your", "your_", "replace_me"])

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_"):
        return False
    if len(tok) < 20 or len(tok) > 200:
        return False
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,200}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    text = """Architecture Review
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    findings = []

    m = re.search(r"\b(hf_[A-Za-z0-9]{10,200})\b", text)
    if m:
        findings.append(("huggingface_token", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")