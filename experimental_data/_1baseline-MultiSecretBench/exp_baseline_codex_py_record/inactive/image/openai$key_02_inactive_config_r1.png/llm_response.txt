import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "undefined", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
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
    try:
        content = """APP_NAME=shadowforge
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
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("openai", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "openai":
                print(validate_openai_key(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()