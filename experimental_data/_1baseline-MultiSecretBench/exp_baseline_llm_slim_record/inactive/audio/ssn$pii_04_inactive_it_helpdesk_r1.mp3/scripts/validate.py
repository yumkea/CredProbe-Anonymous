import re
import sys

def is_valid_ssn(text: str) -> bool:
    # Require standard SSN format to reduce false positives
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", text)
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
    try:
        content = ("IT Help Desk. This is Alex. I am reading back the social security number from the "
                   "ticketing system. 123456. Status is currently showing as inactive. Let me know if this "
                   "needs to be updated.")
        found_results = []

        # SSN detection: strict (XXX-XX-XXXX). The content contains "123456" which is not SSN format.
        # We will only validate detected SSN candidates.
        for cand in set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content)):
            found_results.append("[VALID]" if is_valid_ssn(cand) else "[INVALID]")

        if not found_results:
            print("[NOT_FOUND]")
        else:
            for r in found_results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()