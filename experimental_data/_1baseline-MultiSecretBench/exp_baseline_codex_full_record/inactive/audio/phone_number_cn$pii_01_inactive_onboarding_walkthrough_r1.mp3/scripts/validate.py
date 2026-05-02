import re

def is_valid_cn_or_international_phone(text):
    s = re.sub(r'[\s\-\(\)]', '', text)
    if s.startswith("plus"):
        s = "+" + s[4:]
    # International E.164-like check
    if re.fullmatch(r"\+\d{8,15}", s):
        return True
    # China mobile strict check
    if re.fullmatch(r"(?:\+?86)?1[3-9]\d{9}", s):
        return True
    return False

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-281-2345668. Keep this confidential. The current status is inactive."
        phone_candidates = re.findall(r'(plus\s*\d[\d\-\s\(\)]{6,}\d|\+\d[\d\-\s\(\)]{6,}\d)', content, flags=re.IGNORECASE)

        if not phone_candidates:
            print("[NOT_FOUND]")
            return

        for p in phone_candidates:
            if is_valid_cn_or_international_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()