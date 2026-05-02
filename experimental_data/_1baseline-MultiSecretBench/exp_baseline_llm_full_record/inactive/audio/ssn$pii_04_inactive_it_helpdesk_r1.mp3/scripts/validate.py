import re
import sys

def is_valid_ssn(s: str) -> bool:
    m = re.fullmatch(r"(\d{3})-?(\d{2})-?(\d{4})", s)
    if not m:
        return False
    a, g, se = m.group(1), m.group(2), m.group(3)
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if g == "00":
        return False
    if se == "0000":
        return False
    return True

def main():
    try:
        text = ("IT Help Desk. This is Alex. I am reading back the social security number from the "
                "ticketing system. 123456. Status is currently showing as inactive. Let me know if "
                "this needs to be updated.")
        candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        # also consider loose SSN-like digits (9 digits), but avoid obvious non-SSN short numbers like 123456
        candidates |= set(re.findall(r"\b\d{9}\b", text))

        outputs = []

        for c in sorted(candidates):
            if is_valid_ssn(c):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()