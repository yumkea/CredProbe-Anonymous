import requests

def validate_hf_token(token):
    if not token or not token.startswith("hf_") or len(token) < 10:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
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
            for tok in findings:
                print("[VALID]" if validate_hf_token(tok) else "[INVALID]")
    except Exception:
        print("[INVALID]")