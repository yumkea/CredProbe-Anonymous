import re
import sys

def is_china_id18(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i in range(17):
        total += int(idno[i]) * weights[i]
    check = mapping[total % 11]
    return check == idno[-1].upper()

def main():
    try:
        text = ("Recording this memo for the team before I step out. Just to confirm the ID card number for the "
                "integration test. 11010519491231002X. This credential is currently flagged active in our system.\n")
        found = []

        # China mainland 18-digit ID number detection (strict)
        for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
            found.append(("cn_id18", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "cn_id18":
                sys.stdout.write("[VALID]\n" if is_china_id18(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()