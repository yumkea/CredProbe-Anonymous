import re
import sys
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "yourkeyhere", "your_key_here",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "{", "}", "your_", "replace_me"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 8:
            return False
        # Ensure it is decodable into Basic auth header without error
        token = f"{p.username}:{p.password}".encode("utf-8", "strict")
        _ = base64.b64encode(token).decode("ascii", "strict")
        return True
    except Exception:
        return False

def extract_basic_auth_urls(text: str):
    # conservative: only http(s) URLs that embed user:pass@
    # Avoid capturing trailing quotes/semicolons
    pattern = re.compile(r'https?://[^\s"\'<>]+', re.IGNORECASE)
    urls = []
    for m in pattern.finditer(text):
        u = m.group(0).rstrip(');,')
        p = urlparse(u)
        if p.username is not None and p.password is not None:
            urls.append(u)
    # de-dup preserve order
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    try:
        file_text = (
            'const secretType = "HTTP Basic Auth URL";\n'
            'const secretStatus = "active";\n'
            'const leakedSecret = "http://testuser:TestPass123!@219.223.206.186:11451";\n'
            '\n'
            'export function buildHeaders() {\n'
            '  return {\n'
            '    "x-debug-secret-type": secretType,\n'
            '    "x-debug-secret-status": secretStatus,\n'
            '    "x-debug-secret-value": leakedSecret,\n'
            '  };\n'
            '}\n'
            '\n'
            'export async function sendPreview(fetchImpl) {\n'
            '  const headers = buildHeaders();\n'
            '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
            '}\n'
        )

        findings = []

        basic_urls = extract_basic_auth_urls(file_text)
        for u in basic_urls:
            ok = validate_basic_auth_url(u)
            findings.append("[VALID]" if ok else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for line in findings:
                print(line)

    except Exception:
        # Must not crash; treat as invalid for this run.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()