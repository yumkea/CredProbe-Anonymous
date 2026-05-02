import re
from urllib.parse import urlparse

PLACEHOLDERS = {
    "", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "your_mongodb_connection_uri_here", "<placeholder>", "placeholder", "example", "test", "todo", "null", "none"
}

FILE_TEXT = r'''module.exports = {
  mongoURI: "", // Insert your MongoDB connection URI here
  /* Example DB connection 
    "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    
    */
  secretOrKey: "" // Add your secret string or key here
};
'''

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip()
    if v.lower() in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{3,}", v or ""):
        return True
    if "insert your" in v.lower() or "add your" in v.lower():
        return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    u = uri.strip()
    if not u or is_placeholder(u):
        return False
    if not (u.startswith("mongodb://") or u.startswith("mongodb+srv://")):
        return False
    try:
        p = urlparse(u)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        # Be conservative: require netloc with host
        if not p.netloc:
            return False
        # If credentials are provided, ensure both user and pass exist
        if ("@" in p.netloc) and (p.username is None or p.password is None):
            return False
        return True
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    v = (val or "").strip()
    if not v or is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    return True

def extract_js_string_value(text: str, key: str):
    # Matches: key: "value" or key: 'value'
    m = re.search(r'\b' + re.escape(key) + r'\s*:\s*("([^"\\]*(?:\\.[^"\\]*)*)"|\'([^\'\\]*(?:\\.[^\'\\]*)*)\')', text)
    if not m:
        return None
    # group 2 for double-quoted, group 3 for single-quoted
    val = m.group(2) if m.group(2) is not None else m.group(3)
    # minimal unescape for common sequences
    val = val.replace(r'\"', '"').replace(r"\'", "'").replace(r"\\", "\\")
    return val

def main():
    results = []

    mongo_uri = extract_js_string_value(FILE_TEXT, "mongoURI")
    if mongo_uri is not None:
        try:
            results.append("[VALID]" if validate_mongodb_uri(mongo_uri) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    secret_or_key = extract_js_string_value(FILE_TEXT, "secretOrKey")
    if secret_or_key is not None:
        try:
            results.append("[VALID]" if validate_generic_secret(secret_or_key) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid rather than printing [ERROR]
        print("[INVALID]")