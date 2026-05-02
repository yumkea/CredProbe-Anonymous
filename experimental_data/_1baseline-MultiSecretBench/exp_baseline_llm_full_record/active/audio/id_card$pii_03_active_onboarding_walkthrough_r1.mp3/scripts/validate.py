import re
import sys

def is_valid_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(id_number[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == id_number[-1].upper()

def main():
    try:
        content = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                   "The ID card number assigned to your account is 11010519491231002X. "
                   "Keep this confidential. The current status is active.\n")
        found = []

        for m in re.finditer(r"\b\d{17}[\dXx]\b", content):
            found.append(("cn_id", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "cn_id":
                print("[VALID]" if is_valid_cn_id(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)