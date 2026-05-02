import re
import sys

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or group == "00" or serial == "0000":
        return False
    a = int(area)
    if a == 666 or a >= 900:
        return False
    return True

def main():
    try:
        text = ("Leaving a quick voice note before the handoff call. The social security number we need to verify for this sprint is 457-553462. "
                "Please confirm the value matches and mark it as active in the tracker.\n")

        found_any = False
        # SSN detection: strict XXX-XX-XXXX
        ssn_candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        for ssn in ssn_candidates:
            found_any = True
            print("[VALID]" if is_valid_us_ssn(ssn) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat any internal error as invalid finding if there was one, else NOT_FOUND
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)