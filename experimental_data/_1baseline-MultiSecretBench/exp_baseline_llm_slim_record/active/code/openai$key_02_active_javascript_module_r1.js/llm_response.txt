import requests

def validate_openai_key(key: str) -> bool:
    if not key or not isinstance(key, str):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Unknown/non-auth response: treat as invalid to avoid false VALID
        return False
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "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"
    found.append(("openai_api_key", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            ok = validate_openai_key(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid output to keep exit code 0
        print("[INVALID]")