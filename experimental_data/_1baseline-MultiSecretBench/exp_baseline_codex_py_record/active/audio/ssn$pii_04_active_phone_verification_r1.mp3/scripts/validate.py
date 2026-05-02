import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.groups()
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00" or serial == "0000":
        return False
    return True

if __name__ == "__main__":
    try:
        text = "Support agent, could you please confirm your social security number for account verification? The value we have on record is 457-55-3462. Is that correct?"
        matches = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for ssn in matches:
                print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")