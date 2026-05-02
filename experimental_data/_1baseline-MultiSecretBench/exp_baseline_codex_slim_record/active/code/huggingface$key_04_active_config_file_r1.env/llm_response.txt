import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy",
        "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token: str) -> str:
    t = token.strip().strip('"').strip("'")
    if not t or is_placeholder(t):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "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"
        findings.append(validate_hf_token(leaked_secret))

        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")