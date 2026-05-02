import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def is_placeholder(v):
    if v is None:
        return True
    vv = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "placeholder", "null", "none"
    }
    return vv in placeholders

if __name__ == "__main__":
    results = []
    try:
        mongo_url = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        if mongo_url:
            results.append("[VALID]" if validate_mongodb_uri(mongo_url) else "[INVALID]")

        m = re.search(r"mongodb://([^:]+):([^@]+)@", mongo_url)
        if m:
            user = m.group(1)
            pwd = m.group(2)
            if is_placeholder(user) or len(user) < 1:
                results.append("[INVALID]")
            else:
                results.append("[VALID]")
            if is_placeholder(pwd) or len(pwd) < 8:
                results.append("[INVALID]")
            else:
                results.append("[VALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")