import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "placeholder", "dummy", "sample", "none", "null"
    }
    return s in placeholders

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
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
        content = """APP_NAME=shadowforge
SECRET_TYPE="OpenAI API Key"
SECRET_STATUS="active"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        findings = []
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(validate_openai_key(m.group(1)))

        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()