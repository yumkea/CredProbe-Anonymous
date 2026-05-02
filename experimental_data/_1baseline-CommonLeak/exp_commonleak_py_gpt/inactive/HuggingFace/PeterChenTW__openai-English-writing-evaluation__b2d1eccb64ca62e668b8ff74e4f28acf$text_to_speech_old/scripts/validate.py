import re
import sys
import base64
import json
import requests

FILE_TEXT = r'''
import requests
import soundfile as sf
API_URL = "https://api-inference.huggingface.co/models/facebook/fastspeech2-en-ljspeech"
headers = {"Authorization": "Bearer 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"}
'''

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|changeme|change_me|your[_-]?(?:api[_-]?key|token|secret|password|pass|key)|todo|tbd|placeholder|example|test|null|none|nil)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip("'\"").strip()
    if not v:
        return True
    return bool(PLACEHOLDER_RE.match(v))

def validate_hf_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_hf_tokens(text: str):
    tokens = []
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        tokens.append(m.group(0))
    return list(dict.fromkeys(tokens))

def main():
    try:
        findings = []
        for tok in extract_hf_tokens(FILE_TEXT):
            findings.append(("huggingface_token", tok))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            if kind == "huggingface_token":
                sys.stdout.write(validate_hf_token(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()