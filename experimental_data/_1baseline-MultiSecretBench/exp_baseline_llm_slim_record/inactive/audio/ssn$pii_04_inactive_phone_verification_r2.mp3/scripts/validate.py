import re
import sys

def validate_ssn_like(text):
    s = re.sub(r"[^\d-]", "", text)
    if re.fullmatch(r"\d{3}-\d{2}-\d{4}", s):
        parts = s.split("-")
        area, group, serial = parts[0], parts[1], parts[2]
        if area == "000" or area == "666" or area.startswith("9"):
            return False
        if group == "00" or serial == "0000":
            return False
        return True
    return False

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the social security number. 123456. Please confirm this matches your records. The account is currently inactive."
        found = []

        # SSN detection: only accept strict SSN formats to avoid false positives
        ssn_matches = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content)
        for m in ssn_matches:
            found.append(("ssn", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "ssn":
                print("[VALID]" if validate_ssn_like(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()