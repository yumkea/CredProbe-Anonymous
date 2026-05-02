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

def main():
    try:
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following social security number. 457-55-3462. Your access level is active. Do not share this value over an unsecured channel."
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