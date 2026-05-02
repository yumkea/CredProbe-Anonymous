import re
import requests

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content (hardcoded, no file I/O)
    hf_access_token = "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"

    # Detect HuggingFace token pattern with minimal false positives
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", hf_access_token or ""):
        findings.append(("huggingface_token", hf_access_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_hf_token(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead (pipeline will not mark as ERROR)
        print("[INVALID]")