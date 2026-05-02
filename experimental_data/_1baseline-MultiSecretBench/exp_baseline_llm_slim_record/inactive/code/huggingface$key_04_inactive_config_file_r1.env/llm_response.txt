import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your-token", "your_token", "your api key",
        "your_api_key", "yourapikey", "your_secret", "yourpassword", "password",
        "secret", "token", "apikey", "api_key", "todo", "tbd", "example", "test",
        "<placeholder>", "placeholder", "xxxx", "xxxxx", "xxx", "null", "none"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"[xX\*\-_\.\s]{6,}", v or ""):
        return True
    return False

def validate_huggingface_token(tok: str, timeout: float = 5.0) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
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
    findings = []
    leaked_secret = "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"

    if re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", leaked_secret or ""):
        findings.append(("huggingface_token", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value, timeout=5.0)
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