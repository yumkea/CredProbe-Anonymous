import re
import sys

def is_valid_us_ssn(s: str) -> bool:
    s = s.strip()
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", s)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666" or 900 <= int(area) <= 999:
        return False
    return True

def main():
    try:
        found = []

        # Extracted candidate from provided file content: "123456"
        # Validate as US SSN only if it matches SSN format (XXX-XX-XXXX).
        ssn_candidate = "123456"
        found.append(("ssn", ssn_candidate))

        printed = 0
        for kind, val in found:
            if kind == "ssn":
                if is_valid_us_ssn(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
                printed += 1

        if printed == 0:
            print("[NOT_FOUND]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)