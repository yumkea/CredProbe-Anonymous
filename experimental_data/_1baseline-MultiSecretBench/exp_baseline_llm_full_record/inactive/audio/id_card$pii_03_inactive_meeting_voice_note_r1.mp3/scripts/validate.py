import re
import sys

def validate_china_id(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i, ch in enumerate(idnum[:17]):
        total += int(ch) * weights[i]
    expected = check_map[total % 11]
    return idnum[-1].upper() == expected

def main():
    try:
        text = ("Leaving a quick voice note before the handoff call. The ID card number we need to verify for this sprint is "
                "110105194912310021. Please confirm the value matches and mark it as inactive in the tracker.\n")
        found = []

        # China mainland 18-digit ID number
        for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
            found.append(("id_number_cn", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "id_number_cn":
                ok = validate_china_id(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; mark discovered items as invalid if something went wrong.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()