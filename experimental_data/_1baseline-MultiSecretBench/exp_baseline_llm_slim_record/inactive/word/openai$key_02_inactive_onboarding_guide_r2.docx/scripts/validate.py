import requests

def validate_openai_key(key: str) -> str:
    try:
        if not (isinstance(key, str) and key.startswith("sk-") and len(key) >= 20):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    openai_key = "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"
    found.append(("openai_api_key", openai_key))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        if kind == "openai_api_key":
            print(validate_openai_key(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()