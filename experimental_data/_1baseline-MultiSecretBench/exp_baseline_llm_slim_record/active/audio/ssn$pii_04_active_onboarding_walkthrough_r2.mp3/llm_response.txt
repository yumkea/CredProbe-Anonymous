import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or g == "00" or s == "0000":
        return False
    if a == "666":
        return False
    if 900 <= int(a) <= 999:
        return False
    return True

def main():
    results = []
    content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following social security number. 457-55-3462. Your access level is active. Do not share this value over an unsecured channel."
    ssn = "457-55-3462"

    if ssn in content:
        results.append("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")