import re

def is_placeholder(value: str) -> bool:
    v = (value or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "insert your mongodb connection uri here",
        "add your secret string or key here"
    }
    if v in placeholders:
        return True
    if "your " in v and " here" in v:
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

        # Active assigned values (not comments/examples)
        mongo_match = re.search(r'mongoURI\s*:\s*"([^"]*)"', content)
        secret_match = re.search(r'secretOrKey\s*:\s*"([^"]*)"', content)

        if mongo_match:
            mongo_val = mongo_match.group(1)
            if mongo_val.strip():
                findings.append(("mongo", mongo_val))
        if secret_match:
            secret_val = secret_match.group(1)
            if secret_val.strip():
                findings.append(("secret", secret_val))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            if is_placeholder(val) or len(val.strip()) < 8:
                print("[INVALID]")
            else:
                print("[VALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()