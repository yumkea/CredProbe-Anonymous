import re

def is_valid_cn_or_international_phone(text):
    patterns = [
        r'(?<!\d)\+?86[-\s]?1[3-9]\d[-\s]?\d{4}[-\s]?\d{4}(?!\d)',
        r'(?<!\d)\+?\d{1,3}[-\s]?\d{1,4}[-\s]?\d{6,10}(?!\d)'
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if len(digits) >= 10:
                return True
            return False
    return None

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-381-2345678. Keep this confidential. The current status is active."
        # Normalize spoken "plus"
        normalized = re.sub(r'\bplus\b', '+', content, flags=re.IGNORECASE)

        result = is_valid_cn_or_international_phone(normalized)
        if result is None:
            print("[NOT_FOUND]")
        elif result:
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()