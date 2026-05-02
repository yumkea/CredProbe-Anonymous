import re
import sys

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    # Invalid ranges per SSA guidance
    if area == "000" or area == "666" or (900 <= int(area) <= 999):
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False

    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The social security number under review is 000-12-3456. Marking it inactive and moving to the next item.\n"
        found = []

        # SSN detection (strict)
        for m in re.finditer(r"\b\d{3}-\d{2}-\d{4}\b", text):
            found.append(("ssn", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "ssn":
                    print("[VALID]" if is_valid_ssn(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; pipeline will mark errors separately
        print("[INVALID]")

if __name__ == "__main__":
    main()