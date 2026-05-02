import re
import sys

def is_valid_cn_id18(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i in range(17):
        total += int(idno[i]) * weights[i]
    check = mapping[total % 11]
    return idno[-1].upper() == check

def main():
    try:
        text = ("Recording this memo for the team before I step out. Just to confirm the ID card number for the "
                "integration test. 11010519491231002X. This credential is currently flagged active in our system.")
        found_any = False

        # China mainland 18-digit ID number detection (with checksum)
        for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
            found_any = True
            val = m.group(0)
            if is_valid_cn_id18(val):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; pipeline treats exceptions as [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)