import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    a, b, c = ssn.split("-")
    if a == "000" or a == "666" or (901 <= int(a) <= 999):
        return False
    if b == "00" or c == "0000":
        return False
    return True

def main():
    try:
        text = "Yesterday I validated the social security number for staging. The value is 000-123456, which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not ssn_candidates:
            print("[NOT_FOUND]")
            return
        for ssn in ssn_candidates:
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()