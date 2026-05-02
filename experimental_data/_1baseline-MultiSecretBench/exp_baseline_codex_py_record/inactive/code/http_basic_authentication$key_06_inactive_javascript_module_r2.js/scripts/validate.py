import re
from urllib.parse import urlparse
import socket

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "placeholder"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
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
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        sock = socket.create_connection((p.hostname, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
    try:
        found = []
        text = '''const secretType = "HTTP Basic Auth URL";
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
        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', text)
        if m:
            found.append(("basic_auth_url", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()