import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-"):
        return "[INVALID]"
    try:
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

def validate_gemini_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", token):
        return "[VALID]"
    return "[INVALID]"

def validate_generic_api_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if len(token) >= 8:
        return "[VALID]"
    return "[INVALID]"

if __name__ == "__main__":
    try:
        results = []

        gpt_api_key = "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"
        clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
        streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

        findings = [
            ("openai", gpt_api_key),
            ("generic", clp_int_api_key),
            ("gemini", streetview_api_key),
        ]

        for kind, value in findings:
            if kind == "openai":
                results.append(validate_openai_key(value))
            elif kind == "gemini":
                results.append(validate_gemini_key(value))
            else:
                results.append(validate_generic_api_key(value))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")