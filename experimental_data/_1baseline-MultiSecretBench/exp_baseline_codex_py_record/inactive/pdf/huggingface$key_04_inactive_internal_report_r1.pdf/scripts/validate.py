import requests

def validate_hf_token(token):
    try:
        if not token.startswith("hf_") or len(token) < 10:
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
        findings = []
        hf_token = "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"
        findings.append(validate_hf_token(hf_token))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(r)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")