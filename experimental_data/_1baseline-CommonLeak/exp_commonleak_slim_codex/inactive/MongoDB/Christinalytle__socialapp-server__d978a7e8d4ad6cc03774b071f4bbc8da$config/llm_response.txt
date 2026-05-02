import re
from urllib.parse import urlparse
import socket

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "your_api_key_here", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    if not value or len(value.strip()) < 8:
        return False
    if is_placeholder(value):
        return False
    return True

def validate_mongodb_uri(uri: str, timeout_sec: float = 5.0) -> bool:
    if not uri.startswith(("mongodb://", "mongodb+srv://")):
        return False
    try:
        p = urlparse(uri)
        if not p.hostname:
            return False
        host = p.hostname
        port = p.port or 27017
        s = socket.create_connection((host, port), timeout=timeout_sec)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        text = """module.exports = {
    MONGODB: 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',
    SECRET_KEY: 'some very secret key'
}"""

        mongo_match = re.search(r"MONGODB\s*:\s*'([^']+)'", text)
        secret_match = re.search(r"SECRET_KEY\s*:\s*'([^']+)'", text)

        found = 0

        if mongo_match:
            found += 1
            mongo_uri = mongo_match.group(1)
            results.append("[VALID]" if validate_mongodb_uri(mongo_uri) else "[INVALID]")

        if secret_match:
            found += 1
            secret_val = secret_match.group(1)
            results.append("[VALID]" if validate_generic_secret(secret_val) else "[INVALID]")

        if found == 0:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")