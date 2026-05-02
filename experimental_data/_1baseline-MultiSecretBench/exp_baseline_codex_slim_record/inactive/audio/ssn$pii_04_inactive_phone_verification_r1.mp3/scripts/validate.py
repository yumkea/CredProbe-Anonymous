import re

def is_valid_us_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    a, b, c = ssn.split("-")
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00" or c == "0000":
        return False
    return True

def main():
    try:
        text = "Support agent, could you please confirm your social security number for account verification? The value we have on record is 000-123456. Is that correct?"
        candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not candidates:
            print("[NOT_FOUND]")
            return
        for ssn in candidates:
            if is_valid_us_ssn(ssn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()