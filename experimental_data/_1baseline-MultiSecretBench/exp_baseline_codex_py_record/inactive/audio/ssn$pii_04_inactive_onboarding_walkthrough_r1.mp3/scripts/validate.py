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
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The social security number assigned to your account is 123456. Keep this confidential. The current status is inactive."
        findings = []

        # Detect explicit SSN context and capture candidate value
        m = re.search(r"social security number[^\\d]*([0-9\\-]{6,11})", text, re.IGNORECASE)
        if m:
            findings.append(("ssn", m.group(1).strip()))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "ssn":
                if is_valid_ssn(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()