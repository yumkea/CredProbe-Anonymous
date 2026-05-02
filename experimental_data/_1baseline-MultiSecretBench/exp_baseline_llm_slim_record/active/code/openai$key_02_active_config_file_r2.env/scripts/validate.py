import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "sample",
        "sk-xxxxxxxx", "sk-proj-xxxxxxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{6,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    # Live validation: OpenAI models endpoint
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other status codes treated as invalid for this audit
        return False
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="OpenAI API Key"
SECRET_STATUS="active"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        # Extract LEAKED_SECRET value (quoted)
        m = re.search(r'^\s*LEAKED_SECRET\s*=\s*"(.*?)"\s*$', content, flags=re.MULTILINE)
        if m:
            found.append(("openai", m.group(1)))

        # Also catch any sk- tokens in file (avoid over-reporting by requiring sk- prefix and length)
        for tok in re.findall(r'(?<![A-Za-z0-9_])sk-[A-Za-z0-9_\-]{20,}(?![A-Za-z0-9_\-])', content):
            if ("openai", tok) not in found:
                found.append(("openai", tok))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # Validate each found secret/PII
        for kind, val in found:
            if kind == "openai":
                if is_placeholder(val) or not val.startswith("sk-") or len(val) < 25:
                    sys.stdout.write("[INVALID]\n")
                    continue
                ok = validate_openai_key_live(val, timeout=5.0)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")

    except Exception:
        # Must not raise; print INVALID instead
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()