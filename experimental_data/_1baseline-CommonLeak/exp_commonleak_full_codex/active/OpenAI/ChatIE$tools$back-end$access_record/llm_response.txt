import requests

def validate_openai_key(token):
    try:
        if not isinstance(token, str) or not token.startswith("sk-") or len(token) < 20:
            return "[INVALID]"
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

if __name__ == "__main__":
    try:
        candidates = [
            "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",
            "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",
            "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",
            "2",
        ]
        found_any = False
        for c in candidates:
            found_any = True
            print(validate_openai_key(c))
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")