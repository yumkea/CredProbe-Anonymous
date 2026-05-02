import re
import sys

def cn_id_check(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18 or ""):
        return False
    if id18[:2] == "00":
        return False
    y = int(id18[6:10])
    m = int(id18[10:12])
    d = int(id18[12:14])
    if y < 1900 or y > 2099:
        return False
    if m < 1 or m > 12:
        return False
    if d < 1 or d > 31:
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i in range(17):
        total += int(id18[i]) * weights[i]
    check = mapping[total % 11]
    return check == id18[-1].upper()

def main():
    try:
        text = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                "The ID card number assigned to your account is 110105194912310021. "
                "Keep this confidential. The current status is inactive.")
        found = []

        ids = re.findall(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text)
        for v in ids:
            found.append(("cn_id", v))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "cn_id":
                print("[VALID]" if cn_id_check(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()