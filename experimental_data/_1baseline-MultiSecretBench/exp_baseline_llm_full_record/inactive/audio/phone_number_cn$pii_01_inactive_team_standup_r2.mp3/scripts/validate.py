import re

def is_cn_phone_in_e164(s: str) -> bool:
    s = s.strip()
    if not s.startswith("+86"):
        return False
    rest = s[3:]
    if not re.fullmatch(r"\d{11}", rest):
        return False
    # Mainland China mobile numbers: 13-19 excluding some; use common pattern 1[3-9]
    return re.fullmatch(r"1[3-9]\d{9}", rest) is not None

def main():
    try:
        text = "Yesterday I validated the China phone number for staging. The value is plus 8612812345668. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        found = []

        m = re.search(r"\bplus\s*(86\d{11,12})\b", text, flags=re.IGNORECASE)
        if m:
            digits = m.group(1)
            if digits.startswith("86") and len(digits) == 13:
                phone = "+" + digits
                found.append(("phone", phone))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, phone in found:
            print("[VALID]" if is_cn_phone_in_e164(phone) else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()