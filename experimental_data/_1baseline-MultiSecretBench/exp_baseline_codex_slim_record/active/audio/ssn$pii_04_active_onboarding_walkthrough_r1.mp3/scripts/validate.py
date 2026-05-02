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
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The social security number assigned to your account is 457-55-3462. Keep this confidential. The current status is active."
        ssns = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content)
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