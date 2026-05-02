import re
import sys

def validate_mongodb_uri(uri):
    pattern = re.compile(
        r"^mongodb(?:\+srv)?://"
        r"([^:@/\s]+):([^@/\s]+)@"
        r"([A-Za-z0-9\.\-]+)"
        r"(?::(\d{1,5}))?"
        r"/?\??.*$"
    )
    m = pattern.match(uri.strip())
    if not m:
        return False
    user, pwd, host, port = m.groups()
    if not user or not pwd or not host:
        return False
    if port is not None:
        p = int(port)
        if p < 1 or p > 65535:
            return False
    return True

def main():
    try:
        findings = []

        mongodb_credential = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

        if validate_mongodb_uri(mongodb_credential):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")

        if findings:
            for f in findings:
                print(f)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")
        return

if __name__ == "__main__":
    main()