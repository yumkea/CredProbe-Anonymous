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
        return r.status_code == 200
    except Exception:
        return False

def main():
    findings = []
    token = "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"
    findings.append(validate_hf_token(token))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")