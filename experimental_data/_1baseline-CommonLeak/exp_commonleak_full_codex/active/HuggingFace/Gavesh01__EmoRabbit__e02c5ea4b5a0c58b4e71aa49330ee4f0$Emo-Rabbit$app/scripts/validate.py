import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    bad = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"}
    return s in bad or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token):
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
            return "[INVALID]"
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

def main():
    findings = []
    token = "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"
    findings.append(validate_hf_token(token))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")