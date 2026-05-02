import re
import sys

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area in ("000", "666") or int(area) >= 900:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        text = ("Hi, you have reached the IT support line. For ticket resolution, the social security number "
                "has been set to 000-123456. Current classification in the portal is inactive. Please rotate "
                "after confirming.")
        found = False

        # SSN detection (strict XXX-XX-XXXX)
        for ssn in sorted(set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))):
            found = True
            print("[VALID]" if is_valid_us_ssn(ssn) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding-free scenario would be NOT_FOUND, but on error we emit INVALID.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)