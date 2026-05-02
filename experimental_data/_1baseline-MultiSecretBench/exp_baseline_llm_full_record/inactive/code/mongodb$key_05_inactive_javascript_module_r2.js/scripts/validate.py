import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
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
        if port is None:
            port = 27017 if u.scheme == "mongodb" else 27017

        if not (1 <= int(port) <= 65535):
            return False

        user = u.username
        pwd = u.password
        if user is not None:
            user = unquote(user)
        if pwd is not None:
            pwd = unquote(pwd)

        # Require credentials if present in the URI per leak
        if not user or pwd is None or len(pwd) == 0:
            return False

        # Live validation per spec: only TCP reachability for MongoDB is NOT specified;
        # spec asks pymongo ping. We'll attempt that; if library unavailable or ping fails, mark INVALID.
        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        content = """const secretType = "MongoDB Connection String";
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
"""
        found = []

        # MongoDB connection strings
        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s"\'<>]+', content):
            uri = m.group(0).rstrip(');,')
            found.append(("mongodb_uri", uri))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not raise; choose conservative output
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()