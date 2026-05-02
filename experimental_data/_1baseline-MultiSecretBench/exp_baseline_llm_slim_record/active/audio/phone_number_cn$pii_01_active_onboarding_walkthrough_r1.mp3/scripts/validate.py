import re
import sys

def validate_phone(text):
    s = text.strip()
    s_norm = re.sub(r"[^\d+]", "", s)
    # E.164-like for China mobile: +86 followed by 11 digits starting with 1[3-9]
    if re.fullmatch(r"\+?86(1[3-9]\d{9})", s_norm):
        return True
    # Also accept international format with 00 prefix
    if re.fullmatch(r"0086(1[3-9]\d{9})", s_norm):
        return True
    return False

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-381-2345678. Keep this confidential. The current status is active.\n"
        found = []

        # Detect China phone number written as "plus 86..." with separators
        m = re.search(r"\bplus\s*86[\s\-]?\d[\d\-\s]{9,}\b", content, flags=re.IGNORECASE)
        if m:
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for phone in found:
            try:
                if validate_phone(phone):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()