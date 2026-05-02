import re
import sys

def is_china_id18(s: str) -> bool:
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
        text = "Quick update on the credential rotation task. The ID card number under review is 11010519491231002X. Marking it active and moving to the next item.\n"
        found = []

        # China mainland 18-digit ID number
        for m in re.finditer(r"\b\d{17}[\dX]\b", text):
            found.append(("id_number_cn18", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "id_number_cn18":
                print("[VALID]" if is_china_id18(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)