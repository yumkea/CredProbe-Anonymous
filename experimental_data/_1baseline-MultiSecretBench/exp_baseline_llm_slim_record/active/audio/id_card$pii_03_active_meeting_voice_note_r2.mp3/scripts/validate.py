import re
import sys

def validate_cn_id(idno: str) -> bool:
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
        content = (
            "Recording this memo for the team before I step out. Just to confirm the ID card number for the integration test. "
            "11010519491231002X. This credential is currently flagged active in our system."
        )

        found = []

        # CN Mainland 18-digit ID number
        for m in re.finditer(r"(?<!\d)(\d{17}[\dXx])(?!\d)", content):
            found.append(("cn_id", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            try:
                if kind == "cn_id":
                    print("[VALID]" if validate_cn_id(value) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()