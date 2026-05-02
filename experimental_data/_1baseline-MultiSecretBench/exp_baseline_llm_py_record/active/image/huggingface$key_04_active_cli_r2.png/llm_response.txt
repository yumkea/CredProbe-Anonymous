import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "todo", "tbd", "example", "sample", "test", "xxx",
        "<placeholder>", "placeholder", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if set(v) <= {"x"} and len(v) >= 3:
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,200}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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

    # Extracted from provided file content (hardcoded as required)
    hf_token = "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi"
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
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and must not print [ERROR]
        print("[INVALID]")