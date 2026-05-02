import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or area == "666" or int(area) >= 900:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following social security number. 457-55-3462. Your access level is active. Do not share this value over an unsecured channel."
        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content))
        if not ssns:
            print("[NOT_FOUND]")
            return
        for ssn in sorted(ssns):
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()