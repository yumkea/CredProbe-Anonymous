import re
import sys

def validate_cn_id_18(idn: str) -> bool:
    m = re.fullmatch(r"\d{17}[\dXx]", idn)
    if not m:
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    s = 0
    for i, ch in enumerate(idn[:17]):
        s += int(ch) * weights[i]
    check = mapping[s % 11]
    return check == idn[-1].upper()

def main():
    try:
        findings = []

        # Extracted from provided file content:
        cn_id = "11010519491231002X"
        findings.append(("cn_id_18", cn_id))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "cn_id_18":
                print("[VALID]" if validate_cn_id_18(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()