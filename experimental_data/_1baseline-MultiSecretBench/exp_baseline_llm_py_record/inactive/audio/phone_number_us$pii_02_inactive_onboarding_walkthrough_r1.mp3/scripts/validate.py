import re

def is_valid_us_phone_e164(s: str) -> bool:
    s = s.strip()
    if not s.startswith("+"):
        return False
    digits = re.sub(r"\D", "", s)
    if not digits.startswith("1"):
        return False
    if len(digits) != 11:
        return False
    npa = digits[1:4]
    nxx = digits[4:7]
    if npa[0] in "01" or nxx[0] in "01":
        return False
    if npa == "555":
        return False
    if digits[1:11] == "0000000000":
        return False
    return True

def main():
    try:
        content = (
            "Welcome to the onboarding session. Let me walk you through the credentials. "
            "The US phone number assigned to your account is plus 11115552671. Keep this confidential. "
            "The current status is inactive.\n"
        )

        found = []

        # Detect "plus " + digits (E.164-like without '+')
        m = re.search(r"\bplus\s+(\d{10,15})\b", content, flags=re.IGNORECASE)
        if m:
            digits = m.group(1)
            candidate = "+" + digits
            found.append(("phone", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "phone":
                ok = is_valid_us_phone_e164(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not raise; treat as invalid finding if any, else not found
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()