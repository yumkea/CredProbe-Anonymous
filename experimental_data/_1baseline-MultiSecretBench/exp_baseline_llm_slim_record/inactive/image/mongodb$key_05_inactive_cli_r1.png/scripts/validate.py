import re
import sys
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        findings = []

        # MongoDB connection string
        m = re.search(r'(?mi)^\s*LEAKED_SECRET_VALUE\s*=\s*(mongodb(?:\+srv)?://[^\s]+)\s*$', content)
        if m:
            uri = m.group(1).strip()
            # Basic parse sanity before live validation
            p = urlparse(uri)
            if p.scheme.startswith("mongodb") and p.hostname and (p.port is None or (1 <= int(p.port) <= 65535)):
                findings.append(("mongodb_uri", uri))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value, timeout=5.0)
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