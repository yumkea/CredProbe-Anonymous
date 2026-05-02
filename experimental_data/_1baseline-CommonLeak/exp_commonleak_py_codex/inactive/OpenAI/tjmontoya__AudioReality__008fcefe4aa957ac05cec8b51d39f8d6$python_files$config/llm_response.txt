import re
import requests

def is_placeholder(v):
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "your_api_key_here", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(token):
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

def validate_gemini_key(token):
    if is_placeholder(token):
        return False
    return re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", token) is not None

def validate_generic_secret(token):
    if is_placeholder(token):
        return False
    return len(token.strip()) >= 8

if __name__ == "__main__":
    findings = []

    gpt_api_key = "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"
    clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
    streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

    try:
        findings.append(validate_openai_key(gpt_api_key))
    except Exception:
        findings.append(False)

    try:
        findings.append(validate_generic_secret(clp_int_api_key))
    except Exception:
        findings.append(False)

    try:
        findings.append(validate_gemini_key(streetview_api_key))
    except Exception:
        findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")