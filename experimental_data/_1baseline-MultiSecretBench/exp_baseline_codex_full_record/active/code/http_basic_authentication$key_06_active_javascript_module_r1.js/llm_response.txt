import re
import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        placeholders = {"xxx", "changeme", "your_key_here", "todo", "example", "test", "<placeholder>"}
        if p.username.lower() in placeholders or p.password.lower() in placeholders:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, p.port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        content = '''const secretType = "HTTP Basic Auth URL";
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
}
'''
        findings = []

        m = re.search(r'http://[^"\s]+:[^"\s]+@[^"\s]+', content)
        if m:
            findings.append(("basic_auth_url", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if t == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()