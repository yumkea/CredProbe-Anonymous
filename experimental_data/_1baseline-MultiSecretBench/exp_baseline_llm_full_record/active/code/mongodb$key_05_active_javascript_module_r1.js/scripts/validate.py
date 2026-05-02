import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port
        user = p.username
        pwd = p.password
        if not host:
            return False
        if port is None:
            port = 27017
        if user is None or pwd is None:
            return False
        user = unquote(user)
        pwd = unquote(pwd)
        if len(user) == 0 or len(pwd) == 0:
            return False
        if not (1 <= int(port) <= 65535):
            return False
        return tcp_check(host, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        content = """const secretType = "MongoDB Connection String";
const secretStatus = "active";
const leakedSecret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin";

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
"""
        found = []

        # MongoDB connection string(s)
        for m in re.finditer(r'\b(mongodb(?:\+srv)?://[^\s"\'<>]+)', content):
            found.append(("mongodb_uri", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any internal error
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()