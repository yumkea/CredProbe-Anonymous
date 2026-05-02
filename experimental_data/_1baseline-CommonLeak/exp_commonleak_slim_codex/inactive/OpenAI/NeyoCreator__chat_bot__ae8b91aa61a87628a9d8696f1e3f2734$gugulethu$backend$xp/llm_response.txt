import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "dummy", "null", "none"
    }
    if v in placeholders:
        return True
    for p in ["your_", "example_", "test_", "dummy_"]:
        if v.startswith(p):
            return True
    return False

def validate_openai_key(key: str) -> str:
    if is_placeholder(key):
        return "[INVALID]"
    if not (key.startswith("sk-") and len(key) >= 20):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        openai_key = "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"
        results.append(validate_openai_key(openai_key))
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for item in results:
            print(item)