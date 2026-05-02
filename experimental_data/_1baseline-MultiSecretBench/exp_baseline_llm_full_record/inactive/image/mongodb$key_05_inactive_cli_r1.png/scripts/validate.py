import re
import sys
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "example", "sample", "test", "<placeholder>", "placeholder", "xxx", "xxxx",
        "password", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{6,}", v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or port <= 0 or port > 65535:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not uri or not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = parsed.hostname
        port = parsed.port
        if parsed.scheme == "mongodb+srv":
            return False
        if port is None:
            port = 27017
        user = parsed.username
        pwd = parsed.password
        if user is None or pwd is None:
            return False
        user = unquote(user)
        pwd = unquote(pwd)
        if len(user) == 0 or len(pwd) == 0:
            return False
        if is_placeholder(pwd) or is_placeholder(user):
            return False

        try:
            from pymongo import MongoClient
        except Exception:
            return tcp_check(host, port, timeout=5.0)

        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return False
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False

def extract_targets(text: str):
    targets = []
    for m in re.finditer(r"(?m)^\s*LEAKED_SECRET_VALUE\s*=\s*(.+)\s*$", text):
        val = m.group(1).strip()
        if val:
            targets.append(("mongodb_uri", val))
    if not targets:
        for m in re.finditer(r"\bmongodb(?:\+srv)?://[^\s'\"<>]+", text):
            targets.append(("mongodb_uri", m.group(0)))
    return targets

def main():
    content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
    try:
        targets = extract_targets(content)
        if not targets:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in targets:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()