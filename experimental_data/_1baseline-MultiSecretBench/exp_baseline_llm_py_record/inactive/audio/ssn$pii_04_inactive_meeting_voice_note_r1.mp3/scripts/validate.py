import re
import sys

def validate_ssn(ssn: str) -> bool:
    # US SSN must be exactly XXX-XX-XXXX with additional basic constraints
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    found = []
    content = ("Leaving a quick voice note before the handoff call. The social security number we need to verify "
               "for this sprint is 000-123456. Please confirm the value matches and mark it as inactive in the tracker.\n")

    # Detect SSN-like patterns (strict)
    ssn_candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content))
    for ssn in ssn_candidates:
        found.append(("ssn", ssn))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "ssn":
                print("[VALID]" if validate_ssn(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)