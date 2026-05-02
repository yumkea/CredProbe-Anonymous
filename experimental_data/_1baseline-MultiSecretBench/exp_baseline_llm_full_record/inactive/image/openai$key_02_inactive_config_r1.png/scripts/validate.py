import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'")
    sl = s.lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "null", "none"
    ]
    if sl in placeholders:
        return True
    if any(p in sl for p in ["your_api_key", "your api key", "yourkeyhere", "your_key_here"]):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    k = (key or "").strip().strip('"').strip("'")
    if is_placeholder(k) or not k.startswith("sk-") or len(k) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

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

    m = re.search(r'LEAKED_SECRET\s*=\s*"(sk-[^"\s]+)"', content)
    if m:
        found.append(("openai_key", m.group(1)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "openai_key":
            print(validate_openai_key(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")