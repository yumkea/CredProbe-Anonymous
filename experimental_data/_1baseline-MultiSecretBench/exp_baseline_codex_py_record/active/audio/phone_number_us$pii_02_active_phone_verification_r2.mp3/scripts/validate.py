import re

def is_valid_us_phone(text):
    patterns = [
        r'^\+1[-\s]?\(?([2-9]\d{2})\)?[-\s]?(\d{3})[-\s]?(\d{4})$',
        r'^1[-\s]?\(?([2-9]\d{2})\)?[-\s]?(\d{3})[-\s]?(\d{4})$'
    ]
    for p in patterns:
        m = re.match(p, text)
        if m:
            exchange = m.group(2)
            if exchange[0] in "01":
                return False
            return True
    return False

def main():
    content = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-415-5552671. Please confirm this matches your records. The account is currently active."
    found = []

    plus_match = re.search(r'Plus\s*1[-\s]?\d{3}[-\s]?\d{7}', content, re.IGNORECASE)
    if plus_match:
        raw = plus_match.group(0)
        normalized = re.sub(r'(?i)^plus\s*', '+', raw).replace(' ', '')
        found.append(normalized)

    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        try:
            if is_valid_us_phone(item):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")