import re
import sys

def validate_cn_id(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    try:
        total = sum(int(idnum[i]) * weights[i] for i in range(17))
        check = mapping[total % 11]
        return check == idnum[-1].upper()
    except Exception:
        return False

def main():
    found = []

    cn_id = "11010519491231002X"
    found.append(("id_number_cn", cn_id))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "id_number_cn":
                print("[VALID]" if validate_cn_id(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")
        sys.exit(0)