import requests

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder"
    ]
    return t in placeholders or any(p in t for p in ["<", ">", "your_", "dummy"])

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-") or len(key) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    results = []

    openai_key = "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"
    if openai_key:
        found_any = True
        results.append("[VALID]" if validate_openai_key(openai_key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")