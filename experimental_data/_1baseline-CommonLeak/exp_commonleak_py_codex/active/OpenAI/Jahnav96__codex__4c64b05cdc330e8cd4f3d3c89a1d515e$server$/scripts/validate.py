import re
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_openai_key(key):
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    try:
        content = 'OPENAI_API_KEY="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"'
        m = re.search(r'OPENAI_API_KEY\s*=\s*"([^"]+)"', content)
        if m:
            key = m.group(1).strip()
            results.append("[VALID]" if validate_openai_key(key) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
            return
        for r in results:
            print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()