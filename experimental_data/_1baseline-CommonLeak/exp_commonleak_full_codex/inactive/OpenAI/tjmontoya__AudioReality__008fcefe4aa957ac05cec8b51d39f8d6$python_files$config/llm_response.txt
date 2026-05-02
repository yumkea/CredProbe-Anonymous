import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "apikey", "api_key"
    }
    if s in placeholders:
        return True
    if "your_" in s or "replace" in s:
        return True
    return False

def validate_openai_key(token: str) -> bool:
    if not token.startswith("sk-"):
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_gemini_key(token: str) -> bool:
    if is_placeholder(token):
        return False
    return re.fullmatch(r"AIza[0-9A-Za-z_\-]{35}", token) is not None

def validate_generic_api_key(token: str) -> bool:
    if is_placeholder(token):
        return False
    if len(token) < 8:
        return False
    return re.fullmatch(r"[A-Za-z0-9_\-]{16,128}", token) is not None

def main():
    findings = []

    gpt_api_key = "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"
    clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
    streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

    findings.append(validate_openai_key(gpt_api_key))
    findings.append(validate_generic_api_key(clp_int_api_key))
    findings.append(validate_gemini_key(streetview_api_key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")