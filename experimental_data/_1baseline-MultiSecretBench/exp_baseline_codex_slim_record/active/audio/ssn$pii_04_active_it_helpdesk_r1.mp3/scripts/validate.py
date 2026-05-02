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

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the social security number from the ticketing system. 457-55-3462. Status is currently showing as active. Let me know if this needs to be updated."
        ssns = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not ssns:
            print("[NOT_FOUND]")
            return
        for s in ssns:
            if is_valid_ssn(s):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()