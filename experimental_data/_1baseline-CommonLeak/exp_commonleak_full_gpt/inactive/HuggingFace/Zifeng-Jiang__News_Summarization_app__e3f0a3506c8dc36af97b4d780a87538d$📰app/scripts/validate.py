import re
import requests

def validate_hf_token(token: str) -> bool:
    # Live validation per spec
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # If some other status, treat as invalid per conservative audit
        return False
    except Exception:
        return False

def main():
    try:
        findings = []

        # Extracted from file content
        hf_token = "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"

        # Confirm it matches expected HF token prefix/pattern to avoid false positives
        if hf_token.startswith("hf_") and re.fullmatch(r"hf_[A-Za-z0-9]{30,}", hf_token or ""):
            findings.append(("hf_token", hf_token))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "hf_token":
                ok = validate_hf_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()