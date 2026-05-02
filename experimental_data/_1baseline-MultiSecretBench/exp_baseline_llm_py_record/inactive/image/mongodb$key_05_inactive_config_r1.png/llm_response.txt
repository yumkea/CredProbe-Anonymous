import re
import socket
from urllib.parse import urlparse, unquote


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_conn_string(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port
        if u.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017
        if not (1 <= int(port) <= 65535):
            return False
        # Basic credential presence check (format validation)
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        if not user or not pwd:
            return False
        # Live validation per spec: TCP port reachability check
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False


def main():
    found_any = False
    outputs = []

    content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

    m = re.search(r'LEAKED_SECRET\s*=\s*"(mongodb(?:\+srv)?://[^"]+)"', content, re.IGNORECASE)
    if m:
        found_any = True
        uri = m.group(1)
        try:
            outputs.append("[VALID]" if validate_mongodb_conn_string(uri) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")