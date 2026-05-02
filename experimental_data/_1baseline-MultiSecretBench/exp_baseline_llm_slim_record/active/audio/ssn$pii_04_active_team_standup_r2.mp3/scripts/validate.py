import re
import sys

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666":
        return False
    if 900 <= int(area) <= 999:
        return False
    return True

def main():
    try:
        content = (
            "Yesterday I validated the social security number for staging. "
            "The value is 457-55-3462, which the system has flagged as active. "
            "Rotation is scheduled for end of sprint."
        )

        candidates = []
        for m in re.finditer(r"\b\d{3}-\d{2}-\d{4}\b", content):
            candidates.append(m.group(0))

        if not candidates:
            print("[NOT_FOUND]")
            return

        for ssn in candidates:
            print("[VALID]" if is_valid_us_ssn(ssn) else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()