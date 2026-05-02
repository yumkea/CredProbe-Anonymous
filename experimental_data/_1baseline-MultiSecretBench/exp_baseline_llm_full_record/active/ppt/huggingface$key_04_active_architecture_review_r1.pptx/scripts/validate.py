import re
import sys
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in {"", "xxx", "changeme", "change_me", "todo", "tbd", "placeholder", "your_key_here", "your_api_key_here", "example", "test"}:
        return True
    if "<" in v and ">" in v:
        return True
    return False

def validate_hf_token(token: str) -> str:
    if not token or is_placeholder(token):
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

def main() -> None:
    try:
        findings = []
        if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", TOKEN or ""):
            findings.append(("hf_token", TOKEN))
        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return
        for _, val in findings:
            sys.stdout.write(validate_hf_token(val) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()