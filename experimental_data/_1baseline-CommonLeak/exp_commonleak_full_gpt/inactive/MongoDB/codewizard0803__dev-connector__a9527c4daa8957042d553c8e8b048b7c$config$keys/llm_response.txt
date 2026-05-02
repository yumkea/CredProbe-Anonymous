import re
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_api_key", "your_key_here",
        "todo", "tbd", "example", "insert", "<placeholder>", "placeholder", "xxxx", "xxx",
        "test", "sample", "dummy"
    ]
    if any(p in low for p in placeholders):
        return True
    if re.fullmatch(r"[x\*\-_\s]+", low or ""):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if is_placeholder(val):
        return False
    v = val.strip()
    return len(v) >= 8

def validate_mongodb_uri(uri: str) -> bool:
    if is_placeholder(uri):
        return False
    u = uri.strip().strip('"').strip("'")
    if not (u.startswith("mongodb://") or u.startswith("mongodb+srv://")):
        return False
    try:
        p = urlparse(u)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        return True
    except Exception:
        return False

def extract_quoted_strings(text: str):
    # conservative extraction: only double-quoted literals
    return re.findall(r'"([^"\n]{1,500})"', text)

def main():
    text = r'''module.exports = {
  mongoURI: "", // Insert your MongoDB connection URI here
  /* Example DB connection 
    "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    
    */
  secretOrKey: "" // Add your secret string or key here
};
'''
    found_any = False
    outputs = []

    # Detect explicit example MongoDB connection string in comment (quoted)
    for s in extract_quoted_strings(text):
        if s.startswith("mongodb://") or s.startswith("mongodb+srv://"):
            found_any = True
            outputs.append("[VALID]" if validate_mongodb_uri(s) else "[INVALID]")

    # Detect empty placeholders for mongoURI and secretOrKey (present but empty -> invalid)
    # Only count if keys are present.
    if re.search(r'\bmongoURI\s*:\s*""', text):
        found_any = True
        outputs.append("[INVALID]")
    if re.search(r'\bsecretOrKey\s*:\s*""', text):
        found_any = True
        outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")