import re
import sys

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    outputs = []
    try:
        content = ("This is the Environment Access Guide. Pay attention to the credential details. "
                   "Please note down the following social security number. 457-55-3462. "
                   "Your access level is active. Do not share this value over an unsecured channel.\n")

        ssns = sorted(set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content)))
        for ssn in ssns:
            outputs.append("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)