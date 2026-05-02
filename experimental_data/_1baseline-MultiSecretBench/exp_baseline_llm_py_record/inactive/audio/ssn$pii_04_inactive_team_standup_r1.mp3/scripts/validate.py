import re
import sys

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    # Disallow known invalid patterns (SSA rules / common validation)
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The social security number under review is 000-12-3456. Marking it inactive and moving to the next item.\n"
        found_any = False

        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        for ssn in sorted(ssns):
            found_any = True
            if is_valid_ssn(ssn):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding (but if none detected, still NOT_FOUND)
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)