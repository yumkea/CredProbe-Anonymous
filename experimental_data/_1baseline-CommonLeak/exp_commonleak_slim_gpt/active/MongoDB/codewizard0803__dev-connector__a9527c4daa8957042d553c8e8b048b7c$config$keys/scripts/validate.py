import re
import socket
from urllib.parse import urlparse

FILE_TEXT = r'''module.exports = {
  mongoURI: "", // Insert your MongoDB connection URI here
  /* Example DB connection 
    "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    
    */
  secretOrKey: "" // Add your secret string or key here
};
'''

PLACEHOLDERS = {
    "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "null", "none",
    "insert your", "add your"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    for ph in PLACEHOLDERS:
        if ph and ph in v:
            return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        u = uri.strip().strip('"').strip("'")
        if is_placeholder(u):
            return False
        if not (u.startswith("mongodb://") or u.startswith("mongodb+srv://")):
            return False
        if u.startswith("mongodb+srv://"):
            # Live validation would require DNS SRV and pymongo; do conservative format-only
            parsed = urlparse(u)
            return bool(parsed.hostname)
        parsed = urlparse(u)
        if not parsed.hostname:
            return False
        port = parsed.port if parsed.port else 27017
        if port <= 0 or port > 65535:
            return False
        # Live validation: TCP connect only (safe and fast). True means reachable.
        with socket.create_connection((parsed.hostname, port), timeout=5):
            return True
    except Exception:
        return False

def extract_literals(text: str):
    vals = []
    # mongodb uri in quotes
    for m in re.finditer(r'["\'](mongodb(?:\+srv)?://[^"\']+)["\']', text, flags=re.IGNORECASE):
        vals.append(("mongodb_uri", m.group(1)))
    # generic key assignments like secretOrKey: "..."
    for m in re.finditer(r'\b(secretOrKey|secret|token|api[_-]?key|apikey|password|passwd|pwd|key)\b\s*:\s*["\']([^"\']*)["\']', text, flags=re.IGNORECASE):
        vals.append(("generic_secret", m.group(2)))
    return vals

def validate_generic_secret(val: str) -> bool:
    v = (val or "").strip()
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    # avoid extremely common non-secret words
    if re.fullmatch(r'[a-zA-Z]+', v) and v.lower() in {"password", "secret", "token", "apikey"}:
        return False
    return True

def main():
    try:
        found = extract_literals(FILE_TEXT)

        # Deduplicate
        seen = set()
        items = []
        for typ, val in found:
            key = (typ, val)
            if key in seen:
                continue
            seen.add(key)
            items.append((typ, val))

        results = []
        for typ, val in items:
            if typ == "mongodb_uri":
                results.append("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")
            elif typ == "generic_secret":
                # Only validate if non-empty; empty is placeholder/invalid.
                results.append("[VALID]" if validate_generic_secret(val) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; but do not emit [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()