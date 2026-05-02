import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """module.exports = {
  mongoURI: "", // Insert your MongoDB connection URI here
  /* Example DB connection 
    "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    
    */
  secretOrKey: "" // Add your secret string or key here
};
"""

PLACEHOLDERS = {
    "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "insert", "add"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    if not v:
        return True
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    for p in ["your ", "insert ", "add ", "change", "todo", "placeholder", "example", "test"]:
        if p in vl and len(v) <= 64:
            return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> str:
    try:
        u = uri.strip().strip('"').strip("'").strip()
        if is_placeholder(u):
            return "[INVALID]"
        if not (u.startswith("mongodb://") or u.startswith("mongodb+srv://")):
            return "[INVALID]"
        p = urlparse(u)
        if not p.hostname:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 27017
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        # Live validation requirement: attempt a TCP connect to host:port (best-effort).
        # If reachable, treat as VALID; otherwise INVALID.
        return "[VALID]" if tcp_reachable(p.hostname, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(val: str) -> str:
    try:
        v = val.strip().strip('"').strip("'").strip()
        if is_placeholder(v):
            return "[INVALID]"
        return "[VALID]" if len(v) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_js_string_assignments(text: str):
    # Matches: key: "value" or key: 'value'
    pattern = re.compile(r'(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:\s*("([^"\\]|\\.)*"|\'([^\'\\]|\\.)*\')')
    out = []
    for m in pattern.finditer(text):
        key = m.group(1)
        raw = m.group(2)
        if raw.startswith('"') and raw.endswith('"'):
            val = raw[1:-1]
        elif raw.startswith("'") and raw.endswith("'"):
            val = raw[1:-1]
        else:
            continue
        out.append((key, val))
    return out

def main():
    results = []

    # 1) MongoDB URI: detect in comments/examples too (explicitly present in file)
    for m in re.finditer(r'(mongodb(?:\+srv)?://[^\s"\'<>]+)', FILE_TEXT):
        uri = m.group(1)
        results.append(validate_mongodb_uri(uri))

    # 2) Generic secrets in assignments (mongoURI, secretOrKey) - empty placeholders
    for key, val in extract_js_string_assignments(FILE_TEXT):
        kl = key.lower()
        if any(k in kl for k in ["password", "passwd", "pwd", "secret", "token", "key", "passphrase", "credential", "api_key", "apikey", "auth"]):
            results.append(validate_generic_secret(val))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                r = "[INVALID]"
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for a single undetermined validation error
        print("[INVALID]")