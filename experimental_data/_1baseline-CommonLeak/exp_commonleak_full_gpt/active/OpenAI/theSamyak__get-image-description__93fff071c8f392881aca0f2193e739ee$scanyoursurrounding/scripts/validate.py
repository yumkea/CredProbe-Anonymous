import re
import base64
import json
import socket
import urllib.parse
import requests

AWS_ACCESS_KEY = "AKIAQJYDURIUH7ASYGEB"
AWS_SECRET_KEY = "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"
OPENAI_API_KEY = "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"

PLACEHOLDER_RE = re.compile(r"^(?:x{3,}|your[_-]?key[_-]?here|changeme|change[_-]?me|todo|tbd|null|none|example|test|sample|placeholder|<.*?>)$", re.I)

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip()
    if not v:
        return True
    return bool(PLACEHOLDER_RE.match(v))

def validate_aws_access_key_id(ak: str) -> bool:
    if is_placeholder(ak):
        return False
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", ak.strip()))

def validate_aws_secret_access_key(sk: str) -> bool:
    if is_placeholder(sk):
        return False
    s = sk.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    if is_placeholder(key):
        return False
    k = key.strip()
    if not k.startswith("sk-") or len(k) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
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
    results = []

    # Detected AWS Access Key ID
    try:
        results.append("[VALID]" if validate_aws_access_key_id(AWS_ACCESS_KEY) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Detected AWS Secret Access Key
    try:
        results.append("[VALID]" if validate_aws_secret_access_key(AWS_SECRET_KEY) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Detected OpenAI API key (live validation)
    try:
        results.append("[VALID]" if validate_openai_key_live(OPENAI_API_KEY) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID to keep exit code 0 behavior
        print("[INVALID]")