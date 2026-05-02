import re
import sys

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    # Basic SSA invalid patterns
    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666":
        return False
    if 900 <= int(area) <= 999:
        return False
    return True

def main():
    try:
        text = """Quick update on the credential rotation task. The social security number under review is 457-55-3462. Marking it active and moving to the next item.
"""
        found = []

        # SSN detection (prefer under-reporting; require hyphenated form)
        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        for ssn in ssns:
            found.append(("ssn", ssn))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)