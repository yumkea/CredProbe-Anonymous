import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_openai(token):
    if is_placeholder(token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_gemini_api_key(token):
    if is_placeholder(token):
        return "[INVALID]"
    # AIza + 35 allowed chars => total 39
    if re.fullmatch(r"AIza[A-Za-z0-9_\-]{35}", token):
        return "[VALID]"
    return "[INVALID]"

def validate_generic_secret(v):
    if is_placeholder(v):
        return "[INVALID]"
    if len(v.strip()) >= 8:
        return "[VALID]"
    return "[INVALID]"

def main():
    findings = []

    gpt_api_key = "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"
    clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
    streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

    findings.append(validate_openai(gpt_api_key))
    findings.append(validate_generic_secret(clp_int_api_key))
    findings.append(validate_gemini_api_key(streetview_api_key))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")