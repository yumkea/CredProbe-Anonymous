import re

def is_valid_us_international_phone(text):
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
        content = "Quick update on the credential rotation task. The US phone number under review is plus 11115552671. Marking it inactive and moving to the next item."
        matches = re.findall(r"\b(?:\+?\d[\d\-\s\(\)]{7,}\d)\b", content)
        labels = []
        seen = set()
        for m in matches:
            digits = re.sub(r"\D", "", m)
            if digits in seen:
                continue
            seen.add(digits)
            if len(digits) >= 10:
                if is_valid_us_international_phone(m):
                    labels.append("[VALID]")
                else:
                    labels.append("[INVALID]")
        if labels:
            for lb in labels:
                print(lb)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()