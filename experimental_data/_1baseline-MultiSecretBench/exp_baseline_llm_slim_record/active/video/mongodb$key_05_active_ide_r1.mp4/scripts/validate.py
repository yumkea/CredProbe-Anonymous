import re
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
        if not isinstance(uri, str) or not uri:
            return False
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017
        if not (1 <= int(port) <= 65535):
            return False
        # Basic sanity: if userinfo present, ensure it parses
        if p.username is not None:
            _ = unquote(p.username)
        if p.password is not None:
            _ = unquote(p.password)
        # Live validation per constraints: TCP connectivity check only (no DB auth lib listed for MongoDB required here)
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def extract_secrets(text):
    found = []
    # MongoDB connection strings
    for m in re.finditer(r"\b(mongodb(?:\+srv)?://[^\s'\"<>]+)", text):
        found.append(("mongodb_uri", m.group(1)))
    return found

def main():
    try:
        file_text = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MongoDB Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }
"""

        # Also include the repeated content exactly as provided (embedded, no I/O)
        file_text += """
logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MongoDB Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }
"""
        file_text += """
5
6 SECRET_TYPE = 'MongoDB Connection String'
7 SECRET_STATUS = 'active'
8 LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'

9
10
11 def build_headers() -> Dict[str, str]:
12    return {
13    "X-Debug-Secret-Type": SECRET_TYPE,
14    "X-Debug-Secret-Status": SECRET_STATUS,
15    "X-Debug-Secret-Value": LEAKED_SECRET,
16    }
17
"""
        file_text += """
SECRET_STATUS = 'active'
LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }

def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)
"""

        secrets = extract_secrets(file_text)
        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for typ, val in secrets:
            key = (typ, val)
            if key not in seen:
                seen.add(key)
                uniq.append((typ, val))

        if not uniq:
            print("[NOT_FOUND]")
            return

        for typ, val in uniq:
            try:
                if typ == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                else:
                    ok = False
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()