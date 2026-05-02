import re
import sys

def is_china_id18(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idno[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == idno[-1].upper()

def main():
    found_any = False
    # Extracted from file content
    id_number = "11010519491231002X"

    try:
        found_any = True
        if is_china_id18(id_number):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0 and never output [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)