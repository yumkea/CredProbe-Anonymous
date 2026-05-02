import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "replace_me", "replace-me", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in placeholders):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok or ""):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {tok}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # If service is unavailable or other non-auth error, fall back to format-only
        return True
    except Exception:
        # Network failure: avoid crashing; treat as invalid per instruction on error handling
        return False

def main():
    findings = []

    hf_token = "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi"
    findings.append(("huggingface_token", hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must always exit 0; do not print [ERROR]
        print("[INVALID]")