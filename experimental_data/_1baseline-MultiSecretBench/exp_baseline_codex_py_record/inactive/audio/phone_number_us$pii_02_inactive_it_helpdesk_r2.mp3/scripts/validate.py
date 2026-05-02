import re

def is_valid_phone(text):
    digits = re.sub(r"\D", "", text)
    if len(digits) == 11 and digits.startswith("1"):
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:]
        if npa[0] in "23456789" and nxx[0] in "23456789" and line != "0000":
            return True
        return False
    return False

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 11115552671. Current classification in the portal is inactive. Please rotate after confirming."
        found = re.findall(r"\b(?:\+?\d[\d\-\s\(\)]{7,}\d)\b", content)
        labels = []
        for item in found:
            if is_valid_phone(item):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        if labels:
            for l in labels:
                print(l)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()