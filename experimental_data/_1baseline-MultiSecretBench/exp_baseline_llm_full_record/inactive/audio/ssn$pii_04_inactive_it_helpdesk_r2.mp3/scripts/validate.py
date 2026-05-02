import re

def validate_ssn_like(value: str) -> bool:
    # SSN must be XXX-XX-XXXX (or 9 digits) with basic validity checks
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", value)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or area == "666" or (900 <= int(area) <= 999):
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    found_any = False

    text = ("Hi, you have reached the IT support line. For ticket resolution, the social security number "
            "has been set to 000-123456. Current classification in the portal is inactive. Please rotate "
            "after confirming.\n")

    # Detect SSN in strict format
    ssn_candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))

    if ssn_candidates:
        found_any = True
        for ssn in sorted(ssn_candidates):
            try:
                print("[VALID]" if validate_ssn_like(ssn) else "[INVALID]")
            except Exception:
                print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID rather than raising
        print("[INVALID]")