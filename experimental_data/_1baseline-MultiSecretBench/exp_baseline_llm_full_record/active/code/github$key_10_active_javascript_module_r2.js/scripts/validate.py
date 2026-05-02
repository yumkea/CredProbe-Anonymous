import re
import sys
import base64
import requests

def is_probable_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "your_token_here", "todo", "tbd", "placeholder", "<placeholder>", "example", "test",
        "xxxxxxxx", "xxxxxx", "xxxx", "xxx", "dummy", "sample", "not_a_real"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_github_pat(token: str) -> str:
    if not isinstance(token, str):
        return "[INVALID]"
    token = token.strip()
    if is_probable_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return "[INVALID]"
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": "internal-audit-validator"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = (
            'const secretType = "GitHub Personal Access Token";\n'
            'const secretStatus = "active";\n'
            'const leakedSecret = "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";\n'
            '\n'
            'export function buildHeaders() {\n'
            '  return {\n'
            '    "x-debug-secret-type": secretType,\n'
            '    "x-debug-secret-status": secretStatus,\n'
            '    "x-debug-secret-value": leakedSecret,\n'
            '  };\n'
            '}\n'
            '\n'
            'export async function sendPreview(fetchImpl) {\n'
            '  const headers = buildHeaders();\n'
            '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
            '}\n'
        )

        found = []

        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', text)
        if m:
            token = m.group(1)
            if token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
                found.append(("github_pat", token))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "github_pat":
                print(validate_github_pat(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()