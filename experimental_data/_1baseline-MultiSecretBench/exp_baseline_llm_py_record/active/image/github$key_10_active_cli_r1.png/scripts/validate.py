import re
import sys
import base64
import json
import requests

def github_token_valid(token: str, timeout: float = 5.0) -> bool:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-security-audit-validator"
    }
    r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False

def main():
    try:
        text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=GitHub Personal Access Token
[debug] status=active
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
        findings = []

        m = re.search(r"\bleaked_secret=(ghp_[A-Za-z0-9]{36})\b", text)
        if m:
            findings.append(("github_pat", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if kind == "github_pat":
                    ok = github_token_valid(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)