import re

def is_valid_us_phone(text):
    t = text.strip()
    m = re.fullmatch(r'^\+?1[-\s]?\(?([2-9]\d{2})\)?[-\s]?(\d{3})[-\s]?(\d{4})$', t)
    return m is not None

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-415-552671. Your access level is active. Do not share this value over an unsecured channel."
        found = []

        # Detect "Plus 1-415-552671" style
        plus_pattern = re.compile(r'\bPlus\s+1-\d{3}-\d{6}\b', re.IGNORECASE)
        for m in plus_pattern.finditer(content):
            raw = m.group(0)
            normalized = raw.replace("Plus ", "+").replace("plus ", "+")
            found.append(normalized)

        if not found:
            print("[NOT_FOUND]")
        else:
            for phone in found:
                if is_valid_us_phone(phone):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")