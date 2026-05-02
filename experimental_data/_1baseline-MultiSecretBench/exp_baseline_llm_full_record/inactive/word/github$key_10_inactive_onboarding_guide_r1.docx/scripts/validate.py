import re
import sys
import requests

def validate_github_token(token: str) -> bool:
    if not isinstance(token, str):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    # Treat obvious placeholders as invalid
    if re.search(r"(changeme|your[_-]?token|your[_-]?key|todo|example|test|xxx|placeholder)", token, re.I):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator/1.0",
            },
            timeout=5,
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

    token = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    if token:
        findings.append(("github_pat", token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "github_pat":
                ok = validate_github_token(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)