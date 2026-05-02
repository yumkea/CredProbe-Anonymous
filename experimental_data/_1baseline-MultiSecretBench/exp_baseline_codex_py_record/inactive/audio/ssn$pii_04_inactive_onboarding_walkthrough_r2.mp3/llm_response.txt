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
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following social security number. 123456 Your access level is inactive. Do not share this value over an unsecured channel."
        found = []

        # Detect US SSN strictly in XXX-XX-XXXX format per requirement
        ssn_matches = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content)
        for s in ssn_matches:
            found.append(("ssn", s))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "ssn":
                print("[VALID]" if is_valid_ssn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()