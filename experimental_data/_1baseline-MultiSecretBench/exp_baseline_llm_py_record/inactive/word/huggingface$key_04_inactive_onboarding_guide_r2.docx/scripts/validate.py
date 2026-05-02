import re
import requests

def validate_huggingface_token(token: str) -> str:
    # Format check
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token):
        return "[INVALID]"
    # Live validation
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Unknown status: treat as invalid per conservative policy
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    hf_token = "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"
    findings.append(validate_huggingface_token(hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for label in findings:
        print(label)

if __name__ == "__main__":
    main()