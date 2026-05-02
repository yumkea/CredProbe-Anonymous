import re
import sys

def is_valid_cn_id(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18 or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i in range(17):
        total += int(id18[i]) * weights[i]
    check = check_map[total % 11]
    return id18[-1].upper() == check

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the ID card number has been set to 110105194912310021. Current classification in the portal is inactive. Please rotate after confirming.\n"
        found = []

        # China Mainland 18-digit ID number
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