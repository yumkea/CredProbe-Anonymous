import requests

def validate_hf_token(token):
    try:
        if not token.startswith("hf_") or len(token) < 20:
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        hf_token = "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"
        findings.append(validate_hf_token(hf_token))

        if findings:
            for x in findings:
                print(x)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")