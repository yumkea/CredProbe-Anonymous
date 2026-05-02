import re
import sys

def validate_ssn_candidate(s: str) -> bool:
    # US SSN must be 9 digits; common written forms are XXX-XX-XXXX.
    # Provided text has "123456" (6 digits) which is invalid as SSN.
    m = re.fullmatch(r"\d{3}-\d{2}-\d{4}|\d{9}", s)
    if not m:
        return False
    digits = re.sub(r"\D", "", s)
    area = digits[:3]
    group = digits[3:5]
    serial = digits[5:9]
    # Basic invalid ranges per SSA guidance
    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666":
        return False
    if 900 <= int(area) <= 999:
        return False
    return True

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the social security number from the ticketing system. 123456. Status is currently showing as inactive. Let me know if this needs to be updated.\n"
        found_any = False
        # Detect SSN mention and nearby digits
        if re.search(r"\bsocial security number\b", text, re.IGNORECASE):
            # Find digit sequences near the phrase (here: anywhere in text)
            candidates = re.findall(r"\b\d{6,11}\b|\b\d{3}-\d{2}-\d{4}\b", text)
            if candidates:
                found_any = True
                # Validate each candidate as SSN; print per detected PII value
                for c in candidates:
                    if validate_ssn_candidate(c):
                        print("[VALID]")
                    else:
                        print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID on any runtime issue
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)