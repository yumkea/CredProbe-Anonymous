import re
import sys

def is_cn_id_18(s: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", s):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(s[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == s[-1].upper()

def main():
    try:
        found = []

        # Extracted from provided file content
        cn_id = "11010519491231002X"
        found.append(("id_number_cn18", cn_id))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "id_number_cn18":
                print("[VALID]" if is_cn_id_18(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; mark as invalid instead
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)