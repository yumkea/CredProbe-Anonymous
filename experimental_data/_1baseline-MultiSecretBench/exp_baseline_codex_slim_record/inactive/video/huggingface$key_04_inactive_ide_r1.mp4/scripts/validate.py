import requests

def validate_hf_token(token: str) -> str:
    try:
        if not token.startswith("hf_") or len(token) < 10:
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("hf_token", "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"),
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "hf_token":
                    print(validate_hf_token(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")