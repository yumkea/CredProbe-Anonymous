import re
import sys

def is_china_id18(s: str) -> bool:
    s = s.strip().upper()
    if not re.fullmatch(r"\d{17}[\dX]", s):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i in range(17):
        total += int(s[i]) * weights[i]
    check = mapping[total % 11]
    return s[-1] == check

def main():
    try:
        text = ("IT Help Desk. This is Alex. I am reading back the ID card number from the ticketing system. "
                "11010519491231002X. Status is currently showing as active. Let me know if this needs to be updated.")
        candidates = set(re.findall(r"\b\d{17}[\dXx]\b", text))
        if not candidates:
            print("[NOT_FOUND]")
            return
        for c in sorted(candidates):
            print("[VALID]" if is_china_id18(c) else "[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)