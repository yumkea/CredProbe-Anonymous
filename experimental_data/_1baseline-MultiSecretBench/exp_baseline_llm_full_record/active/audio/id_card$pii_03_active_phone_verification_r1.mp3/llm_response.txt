import re
import sys

def validate_cn_id(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i, ch in enumerate(idn[:17]):
        total += int(ch) * weights[i]
    expected = check_map[total % 11]
    return idn[-1].upper() == expected

def main():
    found = []

    text = ("Support agent, could you please confirm your ID card number for account verification? "
            "The value we have on record is 11010519491231002X. Is that correct?\n")

    ids = set(re.findall(r"\b\d{17}[\dXx]\b", text))
    for idn in ids:
        found.append(("cn_id", idn))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "cn_id":
                sys.stdout.write("[VALID]\n" if validate_cn_id(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")