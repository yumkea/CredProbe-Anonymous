import re
import sys

def is_valid_cn_id18(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dX]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i in range(17):
        total += int(idn[i]) * weights[i]
    check = mapping[total % 11]
    return idn[-1] == check

def main():
    try:
        text = ("IT Help Desk. This is Alex. I am reading back the ID card number from the "
                "ticketing system. 11010519491231002X. Status is currently showing as active. "
                "Let me know if this needs to be updated.\n")
        found_any = False

        # Detect China mainland 18-digit ID number
        for m in re.finditer(r"\b\d{17}[\dX]\b", text):
            found_any = True
            val = m.group(0)
            if is_valid_cn_id18(val):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected occurs.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)