import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_hf_token(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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

def main():
    findings = []

    # Extracted from provided file content
    hf_token = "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"
    findings.append(("huggingface_token", hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "huggingface_token":
            print(validate_hf_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")