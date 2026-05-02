import re
import sys

def cn_id18_is_valid(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i in range(17):
        total += int(idno[i]) * weights[i]
    expected = check_map[total % 11]
    return idno[-1].upper() == expected

def main():
    try:
        text = "Quick update on the credential rotation task. The ID card number under review is 11010519491231002X. Marking it active and moving to the next item.\n"
        found_any = False
        for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
            found_any = True
            val = m.group(0)
            if cn_id18_is_valid(val):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")
    return 0

if __name__ == "__main__":
    sys.exit(main())