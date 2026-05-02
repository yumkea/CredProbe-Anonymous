import re
import sys

def is_valid_cn_id18(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dX]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idn[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return idn[-1] == check

def main():
    try:
        text = "Yesterday I validated the ID card number for staging. The value is 11010519491231002X. Which the system has flagged as active. Rotation is scheduled for end of sprint."
        candidates = set(re.findall(r"\b\d{17}[\dX]\b", text))
        results = []
        for c in sorted(candidates):
            results.append("[VALID]" if is_valid_cn_id18(c) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()