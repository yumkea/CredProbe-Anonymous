import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.match(r"^(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})$", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        token = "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"
        findings.append(validate_github_token(token))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                if f in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(f)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")