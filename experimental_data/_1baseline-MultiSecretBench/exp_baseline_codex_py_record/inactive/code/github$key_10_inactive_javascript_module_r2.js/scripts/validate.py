import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "todo",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.match(r"^(ghp|gho|ghs)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}$", token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit-agent"
            },
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    file_content = '''const secretType = "GitHub Personal Access Token";
const secretStatus = "inactive";
const leakedSecret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
'''

    gh_tokens = re.findall(r'\b(?:ghp|gho|ghs)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b', file_content)
    for t in gh_tokens:
        findings.append(validate_github_token(t))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")