import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder",
        "test", "pass", "password", "user", "username", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username) == 0 or len(p.password) == 0:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((p.hostname, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    text = (
        'const secretType = "HTTP Basic Auth URL";\n'
        'const secretStatus = "active";\n'
        'const leakedSecret = "http://testuser:TestPass123!@219.223.206.186:11451";\n'
        "\n"
        "export function buildHeaders() {\n"
        "  return {\n"
        '    "x-debug-secret-type": secretType,\n'
        '    "x-debug-secret-status": secretStatus,\n'
        '    "x-debug-secret-value": leakedSecret,\n'
        "  };\n"
        "}\n"
    )

    m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', text)
    if m:
        leaked = m.group(1)
        if re.search(r"://[^/\s]+:[^/\s]+@[^/\s]+", leaked):
            results.append(validate_basic_auth_url(leaked))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")