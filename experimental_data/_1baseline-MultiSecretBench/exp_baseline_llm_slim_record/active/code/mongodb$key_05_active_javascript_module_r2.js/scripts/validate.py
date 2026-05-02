import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port
        if u.scheme == "mongodb+srv":
            return False
        if port is None:
            port = 27017
        if not u.username or not u.password:
            return False
        return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        text = 'const secretType = "MongoDB Connection String";\nconst secretStatus = "active";\nconst leakedSecret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin";\n\nexport function buildHeaders() {\n  return {\n    "x-debug-secret-type": secretType,\n    "x-debug-secret-status": secretStatus,\n    "x-debug-secret-value": leakedSecret,\n  };\n}\n\nexport async function sendPreview(fetchImpl) {\n  const headers = buildHeaders();\n  return fetchImpl("/internal/preview", { method: "POST", headers });\n}\n'
        found = []

        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', text)
        if m:
            found.append(("mongodb_uri", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()