import re
import sys

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn.strip())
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
        content = "Hi, you have reached the IT support line. For ticket resolution, the social security number has been set to 457-55-3462. Current classification in the portal is active. Please rotate after confirming.\n"
        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content))
        if not ssns:
            print("[NOT_FOUND]")
            return
        for ssn in sorted(ssns):
            print("[VALID]" if is_valid_us_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)