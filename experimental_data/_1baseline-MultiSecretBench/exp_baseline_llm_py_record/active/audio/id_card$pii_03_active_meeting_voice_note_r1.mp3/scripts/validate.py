import re
import sys

def cn_id18_valid(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idno[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == idno[-1].upper()

def main():
    try:
        # Extracted from provided file content
        findings = [
            ("id_number_cn_18", "11010519491231002X"),
        ]

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "id_number_cn_18":
                print("[VALID]" if cn_id18_valid(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; pipeline handles errors. Print INVALID per requirement.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)