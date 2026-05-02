import re
import sys

def is_china_id18(s: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", s):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i in range(17):
        total += int(s[i]) * weights[i]
    expected = check_map[total % 11]
    return s[-1].upper() == expected

def main():
    try:
        text = "Quick update on the credential rotation task. The ID card number under review is 110105194912310021. Marking it inactive and moving to the next item."
        found_any = False

        ids = set(re.findall(r"(?<!\d)\d{17}[\dXx](?!\d)", text))
        for idn in ids:
            found_any = True
            print("[VALID]" if is_china_id18(idn) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)