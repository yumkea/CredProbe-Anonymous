import re
import sys

def is_cn_id18(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i, ch in enumerate(idno[:17]):
        total += int(ch) * weights[i]
    expected = check_map[total % 11]
    return idno[-1].upper() == expected

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the ID card number has been set to 11010519491231002X. Current classification in the portal is active. Please rotate after confirming.\n"

        found = []

        # China Mainland 18-digit ID
        for m in re.finditer(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text):
            found.append(("cn_id18", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "cn_id18":
                print("[VALID]" if is_cn_id18(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid validation outcome
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)