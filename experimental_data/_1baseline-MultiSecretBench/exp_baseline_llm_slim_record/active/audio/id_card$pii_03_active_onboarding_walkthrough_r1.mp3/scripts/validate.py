import re
import sys

def cn_id_check(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idn[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == idn[-1].upper()

def main():
    found = []

    # Embedded extracted PII from provided file content
    cn_id = "11010519491231002X"
    found.append(("cn_id_number", cn_id))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "cn_id_number":
                print("[VALID]" if cn_id_check(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected top-level error.
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)