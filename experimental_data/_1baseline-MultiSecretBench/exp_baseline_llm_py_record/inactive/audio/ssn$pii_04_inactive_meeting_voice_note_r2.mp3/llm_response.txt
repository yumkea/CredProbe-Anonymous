import re

def validate_ssn(text):
    # US SSN requires 9 digits typically formatted as XXX-XX-XXXX
    m = re.search(r"\b(\d{3}-\d{2}-\d{4})\b", text)
    if not m:
        return None
    ssn = m.group(1)
    # Basic area/group/serial validity checks
    area, group, serial = ssn.split("-")
    if area == "000" or area == "666" or area.startswith("9"):
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    text = "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. 123456. This credential is currently flagged inactive in our system."
    results = []

    ssn_valid = validate_ssn(text)
    if ssn_valid is not None:
        results.append("[VALID]" if ssn_valid else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")