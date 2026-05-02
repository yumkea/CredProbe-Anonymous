import requests

def validate_openai_key(token):
    try:
        if not token or not isinstance(token, str):
            return "[INVALID]"
        t = token.strip()
        if not t.startswith("sk-") or len(t) < 20:
            return "[INVALID]"
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {t}"},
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
        secrets = [
            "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",
            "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",
            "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",
            "2",
        ]
        found = False
        for s in secrets:
            found = True
            print(validate_openai_key(s))
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")