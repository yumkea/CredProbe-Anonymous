import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "yourtokenhere",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test", "xxx", "redacted"
    ]
    return v in placeholders or any(p in v for p in ["<your", "your_", "insert_", "replace_"])

def validate_github_token(tok: str, timeout: float = 5.0) -> bool:
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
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

    content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=GitHub Personal Access Token
[debug] status=inactive
[debug] leaked_secret=ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""

    m = re.search(r"(?m)leaked_secret\s*=\s*(gh[pous]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})\s*$", content)
    if m:
        tok = m.group(1).strip()
        if is_placeholder(tok):
            findings.append(False)
        else:
            findings.append(validate_github_token(tok))
    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in findings:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)