import re

def is_valid_us_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = int(digits[:3])
    exchange = int(digits[3:6])
    if area < 200 or area > 999:
        return False
    if exchange < 200 or exchange > 999:
        return False
    return True

def main():
    try:
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 1-415-55552671. Keep this confidential. The current status is active."
        found = []

        patterns = [
            r"(?:\+?\s*1[-\s]?)?\(?\d{3}\)?[-\s]?\d{3}[-\s]?\d{4}",
            r"plus\s*1[-\s]?\d{3}[-\s]?\d{7,8}",
        ]

        matches = set()
        for p in patterns:
            for m in re.finditer(p, text, flags=re.IGNORECASE):
                matches.add(m.group(0))

        for m in matches:
            found.append(("phone", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "phone":
                if is_valid_us_phone(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()