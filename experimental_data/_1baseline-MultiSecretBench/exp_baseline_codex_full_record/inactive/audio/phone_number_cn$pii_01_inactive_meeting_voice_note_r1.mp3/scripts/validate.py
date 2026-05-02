import re

def is_valid_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("86") and len(digits) == 13:
        mobile = digits[2:]
        return re.fullmatch(r"1[3-9]\d{9}", mobile) is not None
    if len(digits) == 11:
        return re.fullmatch(r"1[3-9]\d{9}", digits) is not None
    return False

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The China phone number we need to verify for this sprint is plus 861-2812345668. Please confirm the value matches and mark it as inactive in the tracker."
        matches = re.findall(r"(?:\+?\d[\d\-\s]{7,}\d)", content)
        results = []
        for m in matches:
            if is_valid_phone(m):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()