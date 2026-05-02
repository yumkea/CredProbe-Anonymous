import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "insert your mongodb connection uri here",
        "add your secret string or key here"
    }
    return s in placeholders or "your " in s and " here" in s

def validate_mongodb_uri(uri: str) -> bool:
    if not uri or is_placeholder(uri):
        return False
    if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
        return False
    p = urlparse(uri)
    return bool(p.scheme and p.netloc)

def validate_generic_secret(v: str) -> bool:
    if v is None:
        return False
    s = v.strip()
    if is_placeholder(s):
        return False
    return len(s) >= 8

def main():
    findings = []

    file_text = """module.exports = {
  mongoURI: "", // Insert your MongoDB connection URI here
  /* Example DB connection 
    "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    
    */
  secretOrKey: "" // Add your secret string or key here
};"""

    # Extract assigned values
    m_mongo = re.search(r'mongoURI\s*:\s*"([^"]*)"', file_text)
    m_secret = re.search(r'secretOrKey\s*:\s*"([^"]*)"', file_text)

    mongo_value = m_mongo.group(1) if m_mongo else None
    secret_value = m_secret.group(1) if m_secret else None

    # Detect explicit example Mongo URI in comment block
    example_mongo_matches = re.findall(r'"(mongodb(?:\+srv)?:\/\/[^"]+)"', file_text)

    # Validate detected values only if non-empty/non-placeholder (prefer under-reporting)
    if mongo_value is not None and mongo_value.strip() and not is_placeholder(mongo_value):
        findings.append("[VALID]" if validate_mongodb_uri(mongo_value) else "[INVALID]")

    if secret_value is not None and secret_value.strip() and not is_placeholder(secret_value):
        findings.append("[VALID]" if validate_generic_secret(secret_value) else "[INVALID]")

    # Treat commented concrete credential-like URI as detected secret
    for uri in example_mongo_matches:
        findings.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")