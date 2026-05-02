import re
import requests

def validate_openai_key(token):
    try:
        if not token.startswith("sk-") or len(token) < 20:
            return "[INVALID]"
        r = requests.get(
            "https://api.openai.com/v1/models",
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

def validate_email(email):
    try:
        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        return "[VALID]" if re.match(pattern, email) else "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        token = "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"
        email = "ishaan@berri.ai"

        findings.append(validate_openai_key(token))
        findings.append(validate_email(email))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f if f in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")