import re
import sys

def is_valid_ssn(ssn: str) -> bool:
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
        text = ("Hi, you have reached the IT support line. For ticket resolution, the social security number has been set to 457-55-3462. "
                "Current classification in the portal is active. Please rotate after confirming.")
        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        if not ssns:
            print("[NOT_FOUND]")
            return
        for ssn in sorted(ssns):
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)