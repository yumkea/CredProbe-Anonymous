import re
import sys
import requests

FILE_TEXT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Hugging Face API Token'
SECRET_STATUS = 'active'
LEAKED_SECRET = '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'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|placeholder|your[_-]?(?:api[_-]?key|token|secret|password)|changeme|change_me|todo|example|test|null|none|na|n/?a)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().strip('"').strip("'")
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    if "<" in s2 and ">" in s2:
        return True
    return False

def detect_hf_tokens(text: str):
    # Hugging Face tokens typically: hf_ + 30+ chars (letters/digits/_-)
    pat = re.compile(r"\bhf_[A-Za-z0-9_-]{20,}\b")
    return list(dict.fromkeys(pat.findall(text)))

def validate_hf_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    # Live validation per instructions
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid (cannot verify usable)
        return False
    except Exception:
        return False

def main():
    findings = []

    hf_tokens = detect_hf_tokens(FILE_TEXT)
    for t in hf_tokens:
        findings.append(("hf_token", t))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "hf_token":
                ok = validate_hf_token(val)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for a failed validation run
        sys.stdout.write("[INVALID]\n")