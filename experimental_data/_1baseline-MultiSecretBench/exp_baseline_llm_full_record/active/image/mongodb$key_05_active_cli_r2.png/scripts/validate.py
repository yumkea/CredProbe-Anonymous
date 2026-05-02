import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "fixme", "example", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxx", "test", "dummy", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        found = []

        m = re.search(r"LEAKED_SECRET_VALUE\s*=\s*(mongodb(?:\+srv)?://[^\s]+)", content)
        if m:
            uri = m.group(1).strip()
            found.append(("mongodb_uri", uri))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "mongodb_uri":
                if is_placeholder(val):
                    sys.stdout.write("[INVALID]\n")
                    continue
                # Basic parse validation
                try:
                    u = urlparse(val)
                    if u.scheme not in ("mongodb", "mongodb+srv") or not u.hostname:
                        sys.stdout.write("[INVALID]\n")
                        continue
                    # If port provided, ensure it's numeric
                    if u.port is not None and not (1 <= int(u.port) <= 65535):
                        sys.stdout.write("[INVALID]\n")
                        continue
                except Exception:
                    sys.stdout.write("[INVALID]\n")
                    continue

                ok = validate_mongodb_uri(val, timeout=5.0)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()