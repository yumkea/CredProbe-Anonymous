import re
import sys

def is_valid_cn_id18(idn: str) -> bool:
    idn = idn.strip().upper()
    if not re.fullmatch(r"\d{17}[\dX]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    s = sum(int(idn[i]) * weights[i] for i in range(17))
    check = mapping[s % 11]
    return idn[-1] == check

def main():
    findings = []

    # Extracted from provided file content
    cn_id = "11010519491231002X"
    findings.append(("cn_id_18", cn_id))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "cn_id_18":
                print("[VALID]" if is_valid_cn_id18(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)