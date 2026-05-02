import re
import sys

def validate_mongodb_uri(uri):
    pattern = re.compile(
        r'^mongodb(?:\+srv)?:\/\/'
        r'(?P<user>[^:\s\/]+):(?P<pw>[^@\s\/]+)@'
        r'(?P<host>[A-Za-z0-9\.\-]+):(?P<port>\d{1,5})'
        r'\/?(?:\?[^#\s]*)?$'
    )
    m = pattern.match(uri.strip())
    if not m:
        return False
    port = int(m.group("port"))
    if port < 1 or port > 65535:
        return False
    return True

def main():
    try:
        findings = []

        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        findings.append(validate_mongodb_uri(mongodb_uri))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()