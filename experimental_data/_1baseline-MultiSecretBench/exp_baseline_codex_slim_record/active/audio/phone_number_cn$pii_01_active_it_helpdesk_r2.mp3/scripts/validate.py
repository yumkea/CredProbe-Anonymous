import re

def is_cn_or_international_phone(text):
    patterns = [
        r'(?<!\d)\+?86[-\s]?1[3-9]\d{9}(?!\d)',
        r'(?<!\d)\+?\d{1,3}[-\s]?\d{6,14}(?!\d)'
    ]
    for p in patterns:
        for m in re.finditer(p, text):
            num = m.group(0)
            digits = re.sub(r'\D', '', num)
            if len(digits) >= 8:
                return True
    return False

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 861-3812345678. Current classification in the portal is active. Please rotate after confirming."
        found = False

        if is_cn_or_international_phone(content):
            found = True
            print("[VALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()