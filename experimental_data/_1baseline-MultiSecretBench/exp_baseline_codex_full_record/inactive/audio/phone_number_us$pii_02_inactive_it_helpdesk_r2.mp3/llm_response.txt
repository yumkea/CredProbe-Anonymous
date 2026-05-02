import re

def is_valid_phone(text):
    digits = re.sub(r"\D", "", text)
    if len(digits) == 11 and digits.startswith("1"):
        npa = digits[1:4]
        nxx = digits[4:7]
        if npa[0] in "01" or nxx[0] in "01":
            return False
        return True
    return False

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 11115552671. Current classification in the portal is inactive. Please rotate after confirming."
        matches = re.findall(r"\b(?:\+?\d[\d\-\s\(\)]{7,}\d)\b", content)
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