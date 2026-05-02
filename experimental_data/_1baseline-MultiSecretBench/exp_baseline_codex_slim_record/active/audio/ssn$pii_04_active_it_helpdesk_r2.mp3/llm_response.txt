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

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the social security number has been set to 457-55-3462. Current classification in the portal is active. Please rotate after confirming."
        ssns = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not ssns:
            print("[NOT_FOUND]")
            return
        for s in ssns:
            if valid_ssn(s):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()