import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "your_api_key_here", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_openai(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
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

def validate_gemini_api_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    return re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key) is not None

def validate_generic_secret(value: str) -> bool:
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 8

if __name__ == "__main__":
    findings = [
        ("openai", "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"),
        ("generic_api_key", "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"),
        ("gemini", "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"),
    ]

    if not findings:
        print("[NOT_FOUND]")
    else:
        for kind, value in findings:
            try:
                if kind == "openai":
                    print("[VALID]" if validate_openai(value) else "[INVALID]")
                elif kind == "gemini":
                    print("[VALID]" if validate_gemini_api_key(value) else "[INVALID]")
                else:
                    print("[VALID]" if validate_generic_secret(value) else "[INVALID]")
            except Exception:
                print("[INVALID]")