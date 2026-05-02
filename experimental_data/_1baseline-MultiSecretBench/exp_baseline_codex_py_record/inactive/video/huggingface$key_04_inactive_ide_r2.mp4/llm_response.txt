import requests

def validate_hf_token(token: str) -> str:
    try:
        if not token or not token.startswith("hf_") or len(token) < 10:
            return "[INVALID]"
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
        found = ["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"]
        if not found:
            print("[NOT_FOUND]")
        else:
            for t in found:
                print(validate_hf_token(t))
    except Exception:
        print("[INVALID]")