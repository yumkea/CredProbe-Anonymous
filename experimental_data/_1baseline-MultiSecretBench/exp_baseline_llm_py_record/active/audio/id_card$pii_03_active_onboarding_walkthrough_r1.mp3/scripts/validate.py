import re
import sys

def validate_china_id18(idn: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idn or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idn[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == idn[-1].upper()

def main():
    try:
        findings = []

        text = "Welcome to the onboarding session. Let me walk you through the credentials. The ID card number assigned to your account is 11010519491231002X. Keep this confidential. The current status is active."

        m = re.search(r"\b(\d{17}[\dXx])\b", text)
        if m:
            idn = m.group(1)
            findings.append(("cn_id_18", idn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "cn_id_18":
                    print("[VALID]" if validate_china_id18(value) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()