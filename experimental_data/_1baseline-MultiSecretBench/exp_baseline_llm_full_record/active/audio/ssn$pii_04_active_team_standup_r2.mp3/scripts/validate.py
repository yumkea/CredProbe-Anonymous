import re
import sys

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn.strip())
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area in ("000", "666") or int(area) >= 900:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        text = ("Yesterday I validated the social security number for staging. The value is 457-55-3462, "
                "which the system has flagged as active. Rotation is scheduled for end of sprint.\n")
        found = []

        for m in re.finditer(r"\b\d{3}-\d{2}-\d{4}\b", text):
            found.append(("ssn", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "ssn":
                print("[VALID]" if is_valid_us_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)