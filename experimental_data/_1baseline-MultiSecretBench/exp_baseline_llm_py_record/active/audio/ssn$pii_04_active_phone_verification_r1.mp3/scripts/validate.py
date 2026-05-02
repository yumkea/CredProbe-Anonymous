import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or g == "00" or s == "0000":
        return False
    if a == "666":
        return False
    if 900 <= int(a) <= 999:
        return False
    return True

def main():
    try:
        text = "Support agent, could you please confirm your social security number for account verification? The value we have on record is 457-55-3462. Is that correct?\n"
        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        if not ssns:
            print("[NOT_FOUND]")
            return
        for ssn in sorted(ssns):
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()