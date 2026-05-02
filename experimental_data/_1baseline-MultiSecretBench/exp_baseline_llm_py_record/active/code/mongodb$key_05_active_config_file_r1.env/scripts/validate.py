import re
import socket
from urllib.parse import urlparse, unquote

FILE_TEXT = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    if not uri or is_placeholder(uri):
        return False
    if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
        return False
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb+srv":
            # SRV requires DNS; do a conservative format-only pass
            return True
        if port is None:
            port = 27017
        if not (1 <= int(port) <= 65535):
            return False
        # Must have some credential material for this leak context; validate parsing
        if p.username is None or p.password is None:
            return False
        _u = unquote(p.username)
        _pw = unquote(p.password)
        if len(_u) == 0 or len(_pw) == 0:
            return False
        # Live check: TCP reachability to MongoDB port
        return tcp_reachable(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def extract_leaked_secret(text: str) -> str:
    m = re.search(r'LEAKED_SECRET\s*=\s*(".*?"|\'.*?\'|[^\r\n]+)', text)
    if not m:
        return ""
    v = m.group(1).strip()
    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
        v = v[1:-1]
    return v.strip()

def main():
    outputs = []
    try:
        leaked = extract_leaked_secret(FILE_TEXT)
        if leaked:
            if leaked.startswith("mongodb://") or leaked.startswith("mongodb+srv://"):
                outputs.append("[VALID]" if validate_mongodb_uri(leaked) else "[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        # Must not crash; on unexpected error, conservatively mark invalid if something was detected else not found
        try:
            leaked = extract_leaked_secret(FILE_TEXT)
            if leaked:
                print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()