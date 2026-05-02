import re
import sys

def validate_us_ssn(text):
    m = re.search(r'\b(\d{3})-(\d{2})-(\d{4})\b', text)
    if not m:
        return None
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666" or 900 <= int(area) <= 999:
        return False
    return True

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the social security number. 123456. Please confirm this matches your records. The account is currently inactive."
        found_any = False

        ssn_validity = validate_us_ssn(content)
        if ssn_validity is not None:
            found_any = True
            print("[VALID]" if ssn_validity else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)