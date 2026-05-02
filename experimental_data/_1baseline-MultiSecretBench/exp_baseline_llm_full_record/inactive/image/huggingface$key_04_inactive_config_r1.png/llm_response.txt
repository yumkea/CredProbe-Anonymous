import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "replace_me", "insert_key", "sample_", "dummy"]):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    hf_token = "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"
    findings.append(("huggingface_token", hf_token))

    outputs = []
    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                outputs.append("[VALID]" if validate_huggingface_token(value) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")