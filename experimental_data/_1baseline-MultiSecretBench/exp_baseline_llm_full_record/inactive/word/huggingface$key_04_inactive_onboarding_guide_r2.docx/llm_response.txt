import re
import requests

def validate_huggingface_token(tok: str) -> str:
    if not isinstance(tok, str) or not tok:
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok):
        return "[INVALID]"
    low = tok.lower()
    placeholders = ["your", "example", "changeme", "todo", "xxx", "placeholder", "test", "sample", "dummy"]
    if any(p in low for p in placeholders):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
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
    token = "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"
    findings.append(("huggingface_token", token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        print(validate_huggingface_token(val))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")