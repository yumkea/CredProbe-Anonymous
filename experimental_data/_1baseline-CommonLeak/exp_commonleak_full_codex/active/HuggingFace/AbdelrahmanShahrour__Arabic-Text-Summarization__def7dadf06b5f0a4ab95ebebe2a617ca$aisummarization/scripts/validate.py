import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "undefined"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token: str) -> str:
    try:
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    token = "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"
    findings.append(validate_hf_token(token))

    if findings:
        for r in findings:
            print(r)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")