import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)", token):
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

def main():
    findings = []
    text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=GitHub Personal Access Token
[debug] status=active
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
    m = re.search(r"leaked_secret=(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)", text)
    if m:
        findings.append(m.group(1))
    if not findings:
        print("[NOT_FOUND]")
        return
    for token in findings:
        print(validate_github_token(token))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")