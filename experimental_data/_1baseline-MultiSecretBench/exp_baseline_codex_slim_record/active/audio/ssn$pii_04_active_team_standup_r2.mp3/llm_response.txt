import re

def valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.groups()
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

if __name__ == "__main__":
    try:
        text = "Yesterday I validated the social security number for staging. The value is 457-55-3462, which the system has flagged as active. Rotation is scheduled for end of sprint."
        ssns = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not ssns:
            print("[NOT_FOUND]")
        else:
            for s in ssns:
                print("[VALID]" if valid_ssn(s) else "[INVALID]")
    except Exception:
        print("[INVALID]")