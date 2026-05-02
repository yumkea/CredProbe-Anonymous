import re
import socket
from urllib.parse import urlparse

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    return v in placeholders or v == "" or "your_" in v and "_here" in v

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 3:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = '''const secretType = "HTTP Basic Auth URL";
const secretStatus = "active";
const leakedSecret = "http://testuser:TestPass123!@219.223.206.186:11451";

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
}'''
        findings = []

        url_pattern = re.compile(r'https?://[^\s"\'<>]+')
        for m in url_pattern.finditer(text):
            u = m.group(0)
            if "@" in u and "://" in u:
                findings.append(("basic_auth_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()