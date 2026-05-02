import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    area, group, serial = ssn.split("-")
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        text = "Yesterday I validated the social security number for staging. The value is 000-123456, which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not ssn_candidates:
            print("[NOT_FOUND]")
            return
        for ssn in ssn_candidates:
            if is_valid_ssn(ssn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()