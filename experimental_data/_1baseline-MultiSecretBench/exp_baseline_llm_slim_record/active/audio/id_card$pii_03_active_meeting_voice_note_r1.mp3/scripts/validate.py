import re
import sys

def validate_china_id18(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum or ""):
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
        found_any = False
        labels = []

        id_number = "11010519491231002X"
        found_any = True
        labels.append("[VALID]" if validate_china_id18(id_number) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for lab in labels:
                print(lab)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)