import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "undefined"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_openai(token: str) -> str:
    if is_placeholder(token) or len(token) < 20 or not token.startswith("sk-"):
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

def validate_gemini_api_key(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", token or ""):
        return "[VALID]"
    return "[INVALID]"

def validate_generic_secret(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if token and len(token.strip()) >= 8:
        return "[VALID]"
    return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("openai", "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"),
            ("generic_api_key", "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"),
            ("gemini", "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "openai":
                    print(validate_openai(value))
                elif kind == "gemini":
                    print(validate_gemini_api_key(value))
                else:
                    print(validate_generic_secret(value))
    except Exception:
        print("[INVALID]")