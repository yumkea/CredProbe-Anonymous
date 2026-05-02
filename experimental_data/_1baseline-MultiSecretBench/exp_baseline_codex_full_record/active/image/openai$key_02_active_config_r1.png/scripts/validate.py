import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "placeholder", "example", "test", "null", "none"
    }
    return s in placeholders

def validate_openai_key_live(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-") or len(token) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_and_validate():
    text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="OpenAI API Key"
SECRET_STATUS="active"
LEAKED_SECRET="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"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    findings = []

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        token = m.group(1).strip()
        if token.startswith("sk-"):
            findings.append(validate_openai_key_live(token))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        detect_and_validate()
    except Exception:
        print("[INVALID]")