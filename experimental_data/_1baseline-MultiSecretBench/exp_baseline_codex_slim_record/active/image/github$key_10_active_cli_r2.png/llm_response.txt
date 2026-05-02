import re
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token):
    if not re.fullmatch(r'(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}', token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit"
            },
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=GitHub Personal Access Token
[debug] status=active
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        findings = []
        token_matches = re.findall(r'(ghp_[A-Za-z0-9]{36,255}|gho_[A-Za-z0-9]{36,255}|ghs_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255})', content)
        for t in token_matches:
            findings.append(("github_token", t))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "github_token":
                print("[VALID]" if validate_github_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()