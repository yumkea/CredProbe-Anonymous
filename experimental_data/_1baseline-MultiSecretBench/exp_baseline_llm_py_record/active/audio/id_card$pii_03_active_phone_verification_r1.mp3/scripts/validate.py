import re
import sys

def china_id_valid(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    s = 0
    for i in range(17):
        s += int(idno[i]) * weights[i]
    return check_map[s % 11] == idno[-1].upper()

def main():
    found = []
    text = "Support agent, could you please confirm your ID card number for account verification? The value we have on record is 11010519491231002X. Is that correct?"
    # China mainland 18-digit ID number
    for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
        found.append(("id_number_cn", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for t, v in found:
        try:
            if t == "id_number_cn":
                print("[VALID]" if china_id_valid(v) else "[INVALID]")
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