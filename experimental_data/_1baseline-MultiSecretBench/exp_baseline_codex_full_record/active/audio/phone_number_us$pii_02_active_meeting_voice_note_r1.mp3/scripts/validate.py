import re

def is_valid_us_like_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    if digits[0] in "01" or digits[3] in "01":
        return False
    return True

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 141-555-52671. Please confirm the value matches and mark it as active in the tracker."
        matches = re.findall(r'(?:\+?\d[\d\-\s\(\)]{7,}\d)', content)
        results = []
        for m in matches:
            if is_valid_us_like_phone(m):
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