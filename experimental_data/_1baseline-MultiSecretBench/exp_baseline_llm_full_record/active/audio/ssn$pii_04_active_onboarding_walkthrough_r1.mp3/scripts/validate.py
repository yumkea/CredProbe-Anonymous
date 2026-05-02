import re

def valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666" or int(area) >= 900:
        return False
    return True

def main():
    try:
        text = (
            "Welcome to the onboarding session. Let me walk you through the credentials. "
            "The social security number assigned to your account is 457-55-3462. "
            "Keep this confidential. The current status is active.\n"
        )

        ssns = sorted(set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)))
        printed = 0
        for ssn in ssns:
            print("[VALID]" if valid_ssn(ssn) else "[INVALID]")
            printed += 1

        if printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()