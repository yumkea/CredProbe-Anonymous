import re

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "insert your mongodb connection uri here",
        "add your secret string or key here"
    }
    if s in placeholders:
        return True
    if "your" in s and "here" in s:
        return True
    return False

def main():
    try:
        content = """module.exports = {
  mongoURI: "", // Insert your MongoDB connection URI here
  /* Example DB connection 
    "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    
    */
  secretOrKey: "" // Add your secret string or key here
};"""

        findings = []

        # Active assigned values only (ignore commented example)
        m_uri = re.search(r'\bmongoURI\s*:\s*"([^"]*)"', content)
        if m_uri:
            val = m_uri.group(1)
            if val != "":
                findings.append(("mongodb_uri", val))
            else:
                # empty credential field counts as detected but invalid placeholder/empty
                findings.append(("mongodb_uri", val))

        m_secret = re.search(r'\bsecretOrKey\s*:\s*"([^"]*)"', content)
        if m_secret:
            val = m_secret.group(1)
            if val != "":
                findings.append(("generic_secret", val))
            else:
                findings.append(("generic_secret", val))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ in ("mongodb_uri", "generic_secret"):
                if is_placeholder(val) or len((val or "").strip()) < 8:
                    print("[INVALID]")
                else:
                    print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()