import re
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "sample", "dummy", "<placeholder>", "placeholder", "xxx"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    if set(v) <= {"x", "*", "-"} and len(v) >= 3:
        return True
    return False

def validate_openai_key(token: str, timeout: float = 5.0) -> str:
    tok = token.strip().strip('"').strip("'")
    if not tok.startswith("sk-") or len(tok) < 20 or is_placeholder(tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Embedded content (no file I/O)
    content = """APP_NAME=shadowforge
SECRET_TYPE="OpenAI API Key"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

    findings = []

    # Detect OpenAI-style keys (sk- / sk-proj-)
    for m in re.finditer(r'(?<![A-Za-z0-9_\-])(sk-(?:proj-)?[A-Za-z0-9_\-]{20,})(?![A-Za-z0-9_\-])', content):
        findings.append(("openai", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "openai":
            print(validate_openai_key(value, timeout=5.0))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per requirement
        print("[INVALID]")