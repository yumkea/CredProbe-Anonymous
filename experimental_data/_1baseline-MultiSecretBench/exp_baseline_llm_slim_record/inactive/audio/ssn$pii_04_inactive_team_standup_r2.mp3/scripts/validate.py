import re
import sys

def validate_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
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
    found = []

    text = "Yesterday I validated the social security number for staging. The value is 000-123456, which the system has flagged as inactive. Rotation is scheduled for end of sprint."

    # SSN detection (strict)
    for m in re.finditer(r"\b\d{3}-\d{2}-\d{4}\b", text):
        found.append(("ssn", m.group(0)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "ssn":
                sys.stdout.write("[VALID]\n" if validate_ssn(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; also must not print [ERROR]
        sys.stdout.write("[INVALID]\n")