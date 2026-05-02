import re

def is_valid_ssn(ssn: str) -> bool:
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
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the social security number has been set to 000-123456. Current classification in the portal is inactive. Please rotate after confirming."
        found = False

        # Strict US SSN pattern only
        for ssn in re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text):
            found = True
            if is_valid_ssn(ssn):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()