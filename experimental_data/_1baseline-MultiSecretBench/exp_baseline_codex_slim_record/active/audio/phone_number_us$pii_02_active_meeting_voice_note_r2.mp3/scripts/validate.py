import re

def is_valid_us_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    if digits[0] in "01" or digits[3] in "01":
        return False
    return True

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-4155552671. This credential is currently flagged active in our system."
        matches = re.findall(r'(?:(?:\+|Plus\s*)?1[-\s]?)?\d{3}[-\s]?\d{3}[-\s]?\d{4}', text, flags=re.IGNORECASE)
        results = []
        for m in matches:
            if is_valid_us_phone(m):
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