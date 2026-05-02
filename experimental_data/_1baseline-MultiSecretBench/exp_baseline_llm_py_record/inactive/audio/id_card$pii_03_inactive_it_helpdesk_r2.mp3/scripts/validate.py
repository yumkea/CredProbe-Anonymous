import re
import sys

def is_china_id18(s: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", s or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(s[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return s[-1].upper() == check

def main():
    try:
        text = ("Hi, you have reached the IT support line. For ticket resolution, the ID card number has been set to "
                "110105194912310021. Current classification in the portal is inactive. Please rotate after confirming.\n")
        found = []

        for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
            found.append(("cn_id18", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "cn_id18":
                sys.stdout.write("[VALID]\n" if is_china_id18(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()