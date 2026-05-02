import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "sample", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s or "example" in s or "changeme" in s:
        return True
    return False

def validate_openai_key(token: str) -> str:
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t) or len(t) < 20 or not t.startswith("sk-"):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        file_content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="OpenAI API Key"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []
        m = re.search(r'LEAKED_SECRET\s*=\s*"(.*?)"', file_content)
        if m:
            findings.append(m.group(1))

        if not findings:
            print("[NOT_FOUND]")
            return

        for secret in findings:
            print(validate_openai_key(secret))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()