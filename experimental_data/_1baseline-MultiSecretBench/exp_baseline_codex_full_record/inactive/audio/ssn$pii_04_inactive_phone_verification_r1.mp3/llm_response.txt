import re

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r'(\d{3})-(\d{2})-(\d{4})', ssn)
    if not m:
        return False
    a, g, s = m.groups()
    if a == "000" or a == "666" or (1 <= int(a) <= 899) is False:
        return False
    if g == "00" or s == "0000":
        return False
    return True

def main():
    try:
        text = "Support agent, could you please confirm your social security number for account verification? The value we have on record is 000-123456. Is that correct?"
        found = re.findall(r'\b\d{3}-\d{2}-\d{4}\b', text)
        if not found:
            print("[NOT_FOUND]")
            return
        for ssn in found:
            print("[VALID]" if is_valid_us_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()