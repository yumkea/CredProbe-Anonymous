import re
import requests

HF_TOKEN = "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"

def validate_hf_token(token: str) -> str:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    if re.search(r"(your[_-]?token|your[_-]?key|changeme|placeholder|example|test|todo|xxx|dummy)", token, re.I):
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
    findings = []
    if HF_TOKEN and HF_TOKEN.startswith("hf_"):
        findings.append(("hf_token", HF_TOKEN))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "hf_token":
            print(validate_hf_token(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")