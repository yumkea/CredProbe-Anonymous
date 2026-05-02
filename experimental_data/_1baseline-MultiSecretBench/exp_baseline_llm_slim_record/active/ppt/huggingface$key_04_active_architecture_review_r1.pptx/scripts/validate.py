import re
import sys
import base64
import json
import requests

TEXT = """Architecture Review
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

PLACEHOLDER_RE = re.compile(r"(changeme|change_me|your[_-]?key|your[_-]?token|your[_-]?secret|todo|tbd|example|sample|test|dummy|placeholder|xxxx+|^x+$)", re.I)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.search(v):
        return True
    if v.lower() in {"none", "null", "nil"}:
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    tok = tok.strip()
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok):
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

def extract_findings(text: str):
    findings = []

    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,200}\b", text):
        findings.append(("huggingface_token", m.group(0)))

    return findings

def main():
    try:
        findings = extract_findings(TEXT)
        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            ok = False
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()