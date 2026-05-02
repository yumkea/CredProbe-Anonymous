import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.port is None:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username) == 0 or len(p.password) == 0:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        try:
            s = socket.create_connection((p.hostname, p.port), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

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

    m = re.search(r'http[s]?://[^/\s:@]+:[^@\s]+@[^/\s:]+:\d+', content)
    if m:
        findings.append(("basic_auth_url", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "basic_auth_url":
            print(validate_basic_auth_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")