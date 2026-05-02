import requests

TOKEN = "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"

def validate_hf_token(token: str) -> str:
    try:
        if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False
    if TOKEN:
        found_any = True
        print(validate_hf_token(TOKEN))
    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()