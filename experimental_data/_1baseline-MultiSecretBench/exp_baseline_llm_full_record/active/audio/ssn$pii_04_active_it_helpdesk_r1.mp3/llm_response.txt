import re
import sys

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    # Basic SSA rules
    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666":
        return False
    if 900 <= int(area) <= 999:
        return False
    return True

def main():
    found = []

    text = (
        "IT Help Desk. This is Alex. I am reading back the social security number from the "
        "ticketing system. 457-55-3462. Status is currently showing as active. Let me know if "
        "this needs to be updated."
    )

    ssn_candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
    for ssn in sorted(ssn_candidates):
        found.append(("ssn", ssn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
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