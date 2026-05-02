import requests

def validate_hf_token(token: str) -> bool:
    try:
        if not token.startswith("hf_") or len(token) < 10:
            return False
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(url, headers=headers, timeout=5)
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