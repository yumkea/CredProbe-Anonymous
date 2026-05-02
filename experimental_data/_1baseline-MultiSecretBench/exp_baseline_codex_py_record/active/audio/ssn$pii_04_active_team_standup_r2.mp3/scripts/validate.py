import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    area, group, serial = ssn.split("-")
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00" or serial == "0000":
        return False
    return True

if __name__ == "__main__":
    try:
        text = "Yesterday I validated the social security number for staging. The value is 457-55-3462, which the system has flagged as active. Rotation is scheduled for end of sprint."
        matches = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for m in matches:
                print("[VALID]" if is_valid_ssn(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")