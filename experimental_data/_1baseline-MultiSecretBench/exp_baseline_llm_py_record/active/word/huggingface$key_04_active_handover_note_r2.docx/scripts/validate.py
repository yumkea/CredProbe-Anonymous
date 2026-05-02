import re
import sys
import requests

TOKEN = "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"

def validate_hf_token(token: str) -> str:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token or ""):
        return "[INVALID]"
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
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []
        if "hf_" in TOKEN:
            findings.append(validate_hf_token(TOKEN))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        sys.stdout.write("\n".join(findings) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()