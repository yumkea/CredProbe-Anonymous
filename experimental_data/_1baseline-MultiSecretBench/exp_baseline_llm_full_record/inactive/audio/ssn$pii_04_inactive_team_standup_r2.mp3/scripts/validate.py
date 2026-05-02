import re
import sys

def validate_us_ssn_format(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666":
        return False
    if 900 <= int(area) <= 999:
        return False
    return True

def main():
    try:
        text = "Yesterday I validated the social security number for staging. The value is 000-123456, which the system has flagged as inactive. Rotation is scheduled for end of sprint.\n"
        found = []

        # US SSN strict pattern
        for ssn in set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)):
            found.append(("ssn", ssn))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "ssn":
                print("[VALID]" if validate_us_ssn_format(value) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected issue
        print("[INVALID]")

if __name__ == "__main__":
    main()