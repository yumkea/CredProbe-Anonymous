import re
import sys

def is_china_id18(s: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", s or ""):
        return False
    if s[:2] not in {
        "11","12","13","14","15","21","22","23","31","32","33","34","35","36","37",
        "41","42","43","44","45","46","50","51","52","53","54","61","62","63","64","65",
        "71","81","82","91"
    }:
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i in range(17):
        total += int(s[i]) * weights[i]
    check = mapping[total % 11]
    return check == s[-1].upper()

def main():
    try:
        findings = []
        id_number = "110105194912310021"
        findings.append(("id_number", id_number))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "id_number":
                print("[VALID]" if is_china_id18(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)