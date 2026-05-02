import re
import sys

def cn_id18_valid(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idn[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == idn[-1].upper()

def main():
    found_any = False
    id_number = "110105194912310021"
    found_any = True
    try:
        if cn_id18_valid(id_number):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID instead
        print("[INVALID]")
        sys.exit(0)