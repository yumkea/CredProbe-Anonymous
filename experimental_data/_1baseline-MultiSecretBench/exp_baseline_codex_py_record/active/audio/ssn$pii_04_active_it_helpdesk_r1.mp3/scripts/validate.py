import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    a, b, c = ssn.split("-")
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00":
        return False
    if c == "0000":
        return False
    return True

if __name__ == "__main__":
    try:
        text = "IT Help Desk. This is Alex. I am reading back the social security number from the ticketing system. 457-55-3462. Status is currently showing as active. Let me know if this needs to be updated."
        findings = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for v in findings:
                print("[VALID]" if is_valid_ssn(v) else "[INVALID]")
    except Exception:
        print("[INVALID]")