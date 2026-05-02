import re

def is_valid_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1") and len(digits) == 11:
        national = digits[1:]
    else:
        national = digits
    if len(national) != 10:
        return False
    npa = national[:3]
    nxx = national[3:6]
    # NANP basic checks: area code and central office code cannot start with 0/1
    if npa[0] in "01" or nxx[0] in "01":
        return False
    return True

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 11115552671. Keep this confidential. The current status is inactive."
        found = []

        # Detect "plus <digits>" style phone
        m = re.search(r"\bplus\s+(\d{10,15})\b", content, flags=re.IGNORECASE)
        if m:
            found.append(m.group(1))

        # Also detect explicit international format if present
        for m2 in re.finditer(r"\+?\d[\d\-\s\(\)]{8,}\d", content):
            cand = m2.group(0)
            digits = re.sub(r"\D", "", cand)
            if 10 <= len(digits) <= 15:
                found.append(digits)

        # de-duplicate
        uniq = []
        seen = set()
        for x in found:
            if x not in seen:
                seen.add(x)
                uniq.append(x)

        if not uniq:
            print("[NOT_FOUND]")
            return

        for p in uniq:
            if is_valid_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()