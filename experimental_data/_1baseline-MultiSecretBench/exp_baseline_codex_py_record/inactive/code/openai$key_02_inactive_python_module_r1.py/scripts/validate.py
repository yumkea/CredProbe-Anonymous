import re
import requests

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "placeholder", "your_api_key_here"
    }
    return low in placeholders or low.startswith("example_") or low.startswith("test_")

def validate_openai_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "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"
        findings.append(validate_openai_key(leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")