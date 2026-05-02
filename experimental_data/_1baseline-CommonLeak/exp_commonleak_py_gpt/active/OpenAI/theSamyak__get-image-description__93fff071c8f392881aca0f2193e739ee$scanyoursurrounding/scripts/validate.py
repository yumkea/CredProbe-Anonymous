import re
import base64
import json
import sys
import socket
from urllib.parse import urlparse

import requests

def safe_print(label):
    sys.stdout.write(label + "\n")

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api[_-]?)?key[_-]?here|changeme|change[_-]?me|todo|tbd|null|none|example|sample|test|dummy|placeholder|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(s2))

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_openai_key_live(key: str, timeout: float = 5.0) -> str:
    k = key.strip()
    if is_placeholder(k) or len(k) < 20 or not k.startswith("sk-"):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    aws_access_key = "AKIAQJYDURIUH7ASYGEB"
    aws_secret_key = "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"
    openai_api_key = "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"

    # AWS Access Key ID (format check only)
    if aws_access_key:
        findings.append("[VALID]" if validate_aws_access_key_id(aws_access_key) else "[INVALID]")

    # AWS Secret Access Key (format check only)
    if aws_secret_key:
        findings.append("[VALID]" if validate_aws_secret_access_key(aws_secret_key) else "[INVALID]")

    # OpenAI API key (live validation)
    if openai_api_key:
        findings.append(validate_openai_key_live(openai_api_key))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for lab in findings:
        safe_print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]; ensure exit code 0 and treat as invalid signal
        safe_print("[INVALID]")