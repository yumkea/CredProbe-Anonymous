import re
import json
import base64

def validate_cn_id(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    s = 0
    for i, ch in enumerate(idn[:17]):
        s += int(ch) * weights[i]
    expected = check_map[s % 11]
    return idn[-1].upper() == expected

def main():
    findings = []

    text = "Yesterday I validated the ID card number for staging. The value is 110105194912310021. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."

    # China mainland 18-digit ID
    for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
        findings.append(("cn_id", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "cn_id":
                print("[VALID]" if validate_cn_id(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()