import re

def is_ssn(s):
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", s):
        return False
    area, group, serial = s.split("-")
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00" or serial == "0000":
        return False
    return True

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the social security number. 123456. Please confirm this matches your records. The account is currently inactive."
        findings = []

        # Detect explicit SSN phrase and nearby number-like token
        if re.search(r"social security number", text, re.IGNORECASE):
            m = re.search(r"social security number\.\s*([0-9\-]{6,15})", text, re.IGNORECASE)
            if m:
                candidate = m.group(1).strip()
                findings.append(("ssn", candidate))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "ssn":
                if is_ssn(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()