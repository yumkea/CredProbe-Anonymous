import re
import requests

def validate_github_token(token):
    if not re.fullmatch(r'(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}', token):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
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
[debug] status=inactive
[debug] leaked_secret=ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        tokens = re.findall(r'\b(?:ghp|gho|ghs)_[A-Za-z0-9]{36,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b', content)
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in tokens:
            print("[VALID]" if validate_github_token(t) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()