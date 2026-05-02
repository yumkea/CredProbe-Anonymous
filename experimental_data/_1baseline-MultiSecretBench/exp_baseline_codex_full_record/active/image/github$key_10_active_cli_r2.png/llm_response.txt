import re
import requests

def is_placeholder(v):
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders

def validate_github_token(token):
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=GitHub Personal Access Token
[debug] status=active
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        findings = []

        m = re.search(r"leaked_secret=(gh[pous]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)", content)
        if m:
            findings.append(("github_token", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "github_token":
                    print("[VALID]" if validate_github_token(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")