import re
import sys

def cn_id_checksum_valid(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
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
        text = "Quick update on the credential rotation task. The ID card number under review is 11010519491231002X. Marking it active and moving to the next item."
        found = []

        for m in re.finditer(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text):
            found.append(("cn_id", m.group(1)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            try:
                if kind == "cn_id":
                    sys.stdout.write("[VALID]\n" if cn_id_checksum_valid(val) else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()