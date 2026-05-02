import re
import sys

def validate_cn_id(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    s = 0
    for i, ch in enumerate(idnum[:17]):
        s += int(ch) * weights[i]
    check = mapping[s % 11]
    return idnum[-1].upper() == check

def main():
    try:
        found = []

        # Extracted from provided file content (hardcoded, no I/O)
        cn_id = "110105194912310021"
        found.append(("cn_id", cn_id))

        any_printed = False
        for kind, value in found:
            if kind == "cn_id":
                sys.stdout.write("[VALID]\n" if validate_cn_id(value) else "[INVALID]\n")
                any_printed = True

        if not any_printed:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; print INVALID instead
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()