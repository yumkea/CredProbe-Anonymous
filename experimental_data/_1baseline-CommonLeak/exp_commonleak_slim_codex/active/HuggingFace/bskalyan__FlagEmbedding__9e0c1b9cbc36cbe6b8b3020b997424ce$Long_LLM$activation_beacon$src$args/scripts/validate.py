import re
import requests

def validate_hf_token(token: str) -> str:
    if not token or len(token) < 10:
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

def main():
    try:
        text = """access_token: Optional[str] = field(
        default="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",
        metadata={'help': 'Huggingface access token.'}
    )"""
        findings = re.findall(r'hf_[A-Za-z0-9]{20,}', text)
        if not findings:
            print("[NOT_FOUND]")
            return
        for tok in findings:
            print(validate_hf_token(tok))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()