import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "sample", "dummy", "none", "null"
    ]
    if s2 in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s2):
        return True
    return False

def validate_openai_key(token: str, timeout: float = 5.0) -> str:
    try:
        tok = token.strip().strip('"').strip("'")
        if is_placeholder(tok):
            return "[INVALID]"
        if not tok.startswith("sk-"):
            return "[INVALID]"
        if len(tok) < 20:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {tok}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Embedded extracted value(s) from provided file content (no file I/O).
    leaked_secret = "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"

    findings = []
    if leaked_secret and leaked_secret.strip():
        findings.append(("openai_api_key", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    # One output line per finding
    for kind, value in findings:
        if kind == "openai_api_key":
            print(validate_openai_key(value, timeout=5.0))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead.
        print("[INVALID]")
        sys.exit(0)