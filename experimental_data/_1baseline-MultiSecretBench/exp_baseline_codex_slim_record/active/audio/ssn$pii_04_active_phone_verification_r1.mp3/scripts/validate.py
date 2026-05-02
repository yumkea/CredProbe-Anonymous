import re

def is_valid_ssn(ssn: str) -> bool:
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
        text = "Support agent, could you please confirm your social security number for account verification? The value we have on record is 457-55-3462. Is that correct?"
        ssns = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not ssns:
            print("[NOT_FOUND]")
        else:
            for s in ssns:
                print("[VALID]" if is_valid_ssn(s) else "[INVALID]")
    except Exception:
        print("[INVALID]")