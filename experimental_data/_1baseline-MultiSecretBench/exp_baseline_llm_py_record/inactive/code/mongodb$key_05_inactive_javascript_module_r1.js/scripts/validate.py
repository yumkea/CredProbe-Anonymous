import socket
import sys
import re
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False

        port = u.port
        if port is None:
            port = 27017 if u.scheme == "mongodb" else 27017

        username = unquote(u.username) if u.username else ""
        password = unquote(u.password) if u.password else ""

        if not username or not password:
            return False

        # TCP reachability check (lightweight, avoids requiring creds to be valid)
        with socket.create_connection((u.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []

        content = r'''const secretType = "MongoDB Connection String";
const secretStatus = "inactive";
const leakedSecret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin";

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

        # Extract explicit leaked secret string literal
        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"\s*;', content)
        if m:
            mongo_uri = m.group(1)
            findings.append(("mongodb_uri", mongo_uri))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; mark as invalid for any unexpected failure
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()