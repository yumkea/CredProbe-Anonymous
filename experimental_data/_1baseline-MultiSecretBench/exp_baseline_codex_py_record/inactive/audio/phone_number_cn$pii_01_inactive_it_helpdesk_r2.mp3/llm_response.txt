import re

def is_valid_cn_or_international_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("86") and len(digits) == 13:
        mobile = digits[2:]
        return bool(re.fullmatch(r"1[3-9]\d{9}", mobile))
    if text.strip().startswith("+"):
        return 8 <= len(digits) <= 15
    return False

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 8612812345668. Current classification in the portal is inactive. Please rotate after confirming."
        found = False

        # Detect explicit international/China phone pattern from sentence
        m = re.search(r"(?:plus|\+)\s*([0-9][0-9\s\-]{7,20})", content, re.IGNORECASE)
        if m:
            found = True
            candidate = "+" + re.sub(r"\D", "", m.group(1))
            if is_valid_cn_or_international_phone(candidate):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()