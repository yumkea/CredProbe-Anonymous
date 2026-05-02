import re

def is_ssn_valid(ssn: str) -> bool:
    m = re.fullmatch(r'(\d{3})-(\d{2})-(\d{4})', ssn)
    if not m:
        return False
    area, group, serial = m.groups()
    if area == "000" or area == "666" or area.startswith("9"):
        return False
    if group == "00" or serial == "0000":
        return False
    return True

def main():
    try:
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The social security number assigned to your account is 123456. Keep this confidential. The current status is inactive."
        found = []

        # Detect explicit SSN mention with nearby numeric value
        for m in re.finditer(r'(?i)social security number[^0-9]{0,30}([0-9\-]{6,20})', text):
            val = m.group(1).strip()
            found.append(("ssn", val))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "ssn":
                if is_ssn_valid(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()