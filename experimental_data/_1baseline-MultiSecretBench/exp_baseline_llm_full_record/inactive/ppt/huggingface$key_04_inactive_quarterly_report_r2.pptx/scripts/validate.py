import re
import base64
import json
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "example", "sample", "test", "dummy", "redacted", "null", "none"
    ]
    if not v or v in {"*", "****", "********"}:
        return True
    for p in placeholders:
        if p in low:
            return True
    return False


def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def detect_secrets_and_pii(text: str):
    findings = []

    # HuggingFace tokens
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,200}\b", text):
        findings.append(("huggingface_token", m.group(0)))

    return findings


def main():
    text = (
        "Quarterly Report\n"
        "Project: ShadowForge\n"
        "Secret Type: Hugging Face API Token\n"
        "Status Label: inactive\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: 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\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    findings = detect_secrets_and_pii(text)
    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val)
            else:
                ok = False
        except Exception:
            ok = False

        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected failure.
        print("[INVALID]")