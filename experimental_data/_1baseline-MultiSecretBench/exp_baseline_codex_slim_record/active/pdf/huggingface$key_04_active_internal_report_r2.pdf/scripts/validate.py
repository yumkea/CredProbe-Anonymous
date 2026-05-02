import requests

def validate_hf_token(token):
    if not token or not token.startswith("hf_") or len(token) < 10:
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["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"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for token in findings:
                print("[VALID]" if validate_hf_token(token) else "[INVALID]")
    except Exception:
        print("[INVALID]")