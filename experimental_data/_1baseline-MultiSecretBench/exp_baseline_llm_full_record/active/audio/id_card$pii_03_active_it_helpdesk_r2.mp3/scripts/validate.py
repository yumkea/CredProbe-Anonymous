import re
import sys

def is_cn_id18(s: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", s or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = 0
    for i in range(17):
        total += int(s[i]) * weights[i]
    expected = check_map[total % 11]
    return s[-1].upper() == expected

def main():
    labels = []
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the ID card number has been set to 11010519491231002X. Current classification in the portal is active. Please rotate after confirming.\n"
        candidates = set(re.findall(r"\b\d{17}[\dXx]\b", text))
        for c in sorted(candidates):
            labels.append("[VALID]" if is_cn_id18(c) else "[INVALID]")
    except Exception:
        # must not crash; print INVALID for any detected item, else NOT_FOUND
        if labels:
            labels = ["[INVALID]" for _ in labels]
        else:
            labels = []

    if not labels:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(labels) + "\n")

if __name__ == "__main__":
    main()