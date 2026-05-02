import requests

def validate_huggingface_token(token: str) -> str:
    try:
        if not token or not token.startswith("hf_") or len(token) < 10:
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    token = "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"
    results = [validate_huggingface_token(token)]
    for line in results:
        print(line)

if __name__ == "__main__":
    main()