import re

def is_ssn_valid(ssn: str) -> bool:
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

        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        findings.extend(("ssn", s) for s in ssn_candidates)

        for _, value in findings:
            if is_ssn_valid(value):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()