import re
import sys

def is_valid_cn_id(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i, ch in enumerate(idnum[:17]):
        total += int(ch) * weights[i]
    expected = check_map[total % 11]
    return idnum[-1].upper() == expected

def main():
    try:
        text = ("Verification Officer. As part of our security check, I will read back the ID card number. "
                "11010519491231002X. Please confirm this matches your records. The account is currently active.")
        found = []

        for m in re.finditer(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text):
            found.append(("cn_id", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "cn_id":
                print("[VALID]" if is_valid_cn_id(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)