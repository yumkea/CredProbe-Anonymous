import re
import sys
import requests

def validate_github_token(token: str) -> bool:
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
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

def extract_secrets(text: str):
    found = []
    for m in re.finditer(r'\bghp_[A-Za-z0-9]{20,}\b', text):
        found.append(("github_pat", m.group(0)))
    for m in re.finditer(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b', text):
        found.append(("github_pat", m.group(0)))
    for m in re.finditer(r'\bgh[os]_[A-Za-z0-9]{20,}\b', text):
        found.append(("github_pat", m.group(0)))
    return found

def main():
    try:
        file_text = (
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

        secrets = extract_secrets(file_text)
        if not secrets:
            print("[NOT_FOUND]")
            return

        for kind, value in secrets:
            ok = False
            if kind == "github_pat":
                ok = validate_github_token(value)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()