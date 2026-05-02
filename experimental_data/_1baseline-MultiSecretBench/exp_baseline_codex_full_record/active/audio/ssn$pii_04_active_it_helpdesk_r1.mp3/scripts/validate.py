import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    a, g, s = ssn.split("-")
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if g == "00":
        return False
    if s == "0000":
        return False
    return True

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the social security number from the ticketing system. 457-55-3462. Status is currently showing as active. Let me know if this needs to be updated."
        ssns = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not ssns:
            print("[NOT_FOUND]")
            return
        for ssn in ssns:
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()