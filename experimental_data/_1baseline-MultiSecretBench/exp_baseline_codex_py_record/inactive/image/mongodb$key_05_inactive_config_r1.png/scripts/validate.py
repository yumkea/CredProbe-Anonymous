import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.scheme or not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if not p.username.strip() or not p.password.strip():
            return False
        if p.scheme == "mongodb://":
            port = p.port if p.port else 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((p.hostname, port))
            finally:
                s.close()
            return True
        return True
    except Exception:
        return False

def detect_secrets_and_pii(text):
    findings = []
    mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s"\'`]+', text)
    for m in mongo_matches:
        findings.append(("mongodb", m))
    return findings

def main():
    try:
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
        findings = detect_secrets_and_pii(content)
        if not findings:
            print("[NOT_FOUND]")
            return
        for t, v in findings:
            if t == "mongodb":
                print("[VALID]" if validate_mongodb_uri(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()