import re
import sys

def validate_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    # Basic SSN validity rules
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        # Extracted candidate from provided file content
        candidates = ["000-123456"]  # not SSN format (missing hyphen segment)
        found_any = False

        for c in candidates:
            # Determine if it looks like an SSN candidate at all
            if re.search(r"\d{3}-\d{2}-\d{4}", c) or re.fullmatch(r"\d{3}-\d{6}", c):
                found_any = True
                if validate_ssn(c):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID on any runtime error
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)