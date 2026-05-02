import re
from urllib.parse import urlparse
import socket

def is_placeholder(v: str) -> bool:
    x = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "none", "null", "undefined"
    }
    return x in placeholders or x.startswith("your_") or x.endswith("_here")

def validate_generic_secret(value: str) -> str:
    if not value or is_placeholder(value):
        return "[INVALID]"
    return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"

def validate_mongodb_uri(uri: str) -> str:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return "[INVALID]"
        p = urlparse(uri)
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return "[INVALID]"
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """module.exports = {
    MONGODB: 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',
    SECRET_KEY: 'some very secret key'
}"""

    m_mongo = re.search(r"MONGODB:\s*'([^']+)'", content)
    if m_mongo:
        findings.append(validate_mongodb_uri(m_mongo.group(1)))

    m_secret = re.search(r"SECRET_KEY:\s*'([^']+)'", content)
    if m_secret:
        findings.append(validate_generic_secret(m_secret.group(1)))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")