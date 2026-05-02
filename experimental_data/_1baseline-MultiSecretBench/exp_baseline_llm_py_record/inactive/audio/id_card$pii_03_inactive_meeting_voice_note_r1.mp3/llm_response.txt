import re
import sys

def cn_id_check(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    s = 0
    for i in range(17):
        s += int(idno[i]) * weights[i]
    check = mapping[s % 11]
    return check == idno[-1].upper()

def main():
    try:
        found = []

        text = ("Leaving a quick voice note before the handoff call. The ID card number we need to verify for this sprint is "
                "110105194912310021. Please confirm the value matches and mark it as inactive in the tracker.\n")

        m = re.search(r"\b(\d{17}[\dXx])\b", text)
        if m:
            found.append(("cn_id", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "cn_id":
                print("[VALID]" if cn_id_check(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()