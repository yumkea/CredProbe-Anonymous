import re
import sys

def validate_mongodb_uri(uri: str) -> bool:
    pattern = re.compile(
        r"^mongodb(?:\+srv)?:\/\/"
        r"(?P<user>[^:\s\/]+):(?P<pwd>[^@\s\/]+)@"
        r"(?P<host>[A-Za-z0-9\.\-]+)"
        r"(?::(?P<port>\d{1,5}))?"
        r"(?:\/[^?\s]*)?"
        r"(?:\?[^#\s]*)?$"
    )
    m = pattern.match(uri)
    if not m:
        return False
    port = m.group("port")
    if port is not None:
        p = int(port)
        if p < 1 or p > 65535:
            return False
    if len(m.group("user")) < 1 or len(m.group("pwd")) < 1:
        return False
    return True

def main():
    try:
        findings = []

        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        findings.append(validate_mongodb_uri(mongodb_uri))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)