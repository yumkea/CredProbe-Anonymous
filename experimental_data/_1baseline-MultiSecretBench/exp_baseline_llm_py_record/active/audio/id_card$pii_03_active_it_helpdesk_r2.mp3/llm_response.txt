import re
import sys

def validate_china_id18(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    s = 0
    for i, ch in enumerate(idn[:17]):
        s += int(ch) * weights[i]
    check = mapping[s % 11]
    return idn[-1].upper() == check

def main():
    findings = []
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the ID card number has been set to 11010519491231002X. Current classification in the portal is active. Please rotate after confirming."
        for m in re.finditer(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text):
            findings.append(("cn_id18", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "cn_id18":
                print("[VALID]" if validate_china_id18(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid for any intended output.
        if findings:
            for _ in findings:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()