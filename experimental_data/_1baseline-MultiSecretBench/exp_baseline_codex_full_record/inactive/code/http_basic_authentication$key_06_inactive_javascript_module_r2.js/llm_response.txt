import re
from urllib.parse import urlparse
import socket

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if p.username.strip() == "" or p.password.strip() == "":
            return False
        placeholders = {
            "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
            "example", "test", "password", "passwd", "secret"
        }
        if p.username.lower() in placeholders or p.password.lower() in placeholders:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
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
        findings = []
        basic_url_pattern = re.compile(r'https?://[^\s"\'`]+:[^\s"\'`]+@[^\s"\'`]+')
        for m in basic_url_pattern.finditer(content):
            val = m.group(0).rstrip('",;')
            findings.append(("basic_auth_url", val))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()