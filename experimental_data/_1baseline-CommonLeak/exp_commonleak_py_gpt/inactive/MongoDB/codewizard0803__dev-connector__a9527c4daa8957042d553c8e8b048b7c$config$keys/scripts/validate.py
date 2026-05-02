import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key", "yourtoken", "your token",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "dummy", "xxx", "xxxx",
        "insert ", "add your", "replace_me", "replace me", "test", "testuser", "testpass"
    ]
    if any(p in low for p in placeholders):
        return True
    return False

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    u = uri.strip()
    if not (u.startswith("mongodb://") or u.startswith("mongodb+srv://")):
        return False
    if u.startswith("mongodb+srv://"):
        # Without DNS checks, treat as format-only
        parsed = urlparse(u)
        return bool(parsed.hostname)
    parsed = urlparse(u)
    if not parsed.hostname:
        return False
    host = parsed.hostname
    port = parsed.port or 27017
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    # Embedded extracted candidates from provided file content
    candidates = []

    # Example MongoDB URI found in comment block
    mongo_example = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    candidates.append(("mongodb_uri", mongo_example))

    outputs = []
    for kind, val in candidates:
        try:
            if kind == "mongodb_uri":
                if is_placeholder(val):
                    outputs.append("[INVALID]")
                else:
                    ok = validate_mongodb_uri(val, timeout=5.0)
                    outputs.append("[VALID]" if ok else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return
    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID per requirements
        print("[INVALID]")