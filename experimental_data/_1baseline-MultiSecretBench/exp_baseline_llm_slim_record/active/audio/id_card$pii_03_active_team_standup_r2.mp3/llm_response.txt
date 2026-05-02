import re
import sys

def cn_id_check(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    s = 0
    for i, ch in enumerate(idn[:17]):
        s += int(ch) * weights[i]
    expected = check_map[s % 11]
    return idn[-1].upper() == expected

def main():
    try:
        text = "Yesterday I validated the ID card number for staging. The value is 11010519491231002X. Which the system has flagged as active. Rotation is scheduled for end of sprint.\n"
        candidates = re.findall(r"\b\d{17}[\dXx]\b", text)
        found_any = False
        for c in candidates:
            found_any = True
            if cn_id_check(c):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()