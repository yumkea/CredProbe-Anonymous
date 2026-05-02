import re
import sys
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
    "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "example", "test", "<placeholder>"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    if v in {"password", "pass", "secret", "token", "apikey", "api_key"}:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname:
        return False
    if p.username is None or p.password is None:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    if len(p.password) < 6:
        return False
    port = p.port
    if port is not None and not (1 <= port <= 65535):
        return False
    return True

def main():
    try:
        text = (
            'const secretType = "HTTP Basic Auth URL";\n'
            'const secretStatus = "inactive";\n'
            'const leakedSecret = "http://testuser:TestPass124!@219.223.206.186:11451";\n'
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

        found_any = False
        results = []

        # Detect URL-embedded basic auth
        url_basic_auth = "http://testuser:TestPass124!@219.223.206.186:11451"
        if url_basic_auth in text:
            found_any = True
            results.append("[VALID]" if validate_basic_auth_url(url_basic_auth) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)

    except Exception:
        # Must not crash; print INVALID for any detected item if possible.
        # If nothing was detected due to exception, treat as NOT_FOUND to avoid false positives.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()