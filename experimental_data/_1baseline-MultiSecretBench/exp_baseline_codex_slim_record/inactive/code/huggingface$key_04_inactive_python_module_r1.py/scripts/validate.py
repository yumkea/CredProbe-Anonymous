import requests

def validate_hf_token(token: str) -> str:
    if not token or not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    placeholders = {"xxx", "changeme", "your_key_here", "todo", "example", "test", "<placeholder>"}
    if token.strip().lower() in placeholders:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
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
        leaked_secret = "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"
        print(validate_hf_token(leaked_secret))
    except Exception:
        print("[INVALID]")