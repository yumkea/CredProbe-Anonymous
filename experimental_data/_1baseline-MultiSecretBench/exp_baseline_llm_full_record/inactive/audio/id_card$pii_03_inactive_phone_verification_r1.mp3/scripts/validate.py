import re
import sys

def is_china_id18(s: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", s):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = sum(int(s[i]) * weights[i] for i in range(17))
    check = mapping[total % 11]
    return s[-1].upper() == check

def main():
    try:
        text = "Support agent, could you please confirm your ID card number for account verification? The value we have on record is 110105194912310021. Is that correct?\n"
        candidates = set(re.findall(r"\b\d{17}[\dXx]\b", text))
        outputs = []
        for c in sorted(candidates):
            outputs.append("[VALID]" if is_china_id18(c) else "[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; treat as invalid validation result
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)