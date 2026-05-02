import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "passwd", "secret", "token", "api_key", "apikey"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        if not (1 <= int(port) <= 65535):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, int(port)))
            return True
        except Exception:
            return False
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    content = '''const secretType = "HTTP Basic Auth URL";
const secretStatus = "inactive";
const leakedSecret = "http://testuser:TestPass124!@219.223.206.186:11451";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
'''
    m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', content)
    if m:
        findings.append(("basic_auth_url", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")