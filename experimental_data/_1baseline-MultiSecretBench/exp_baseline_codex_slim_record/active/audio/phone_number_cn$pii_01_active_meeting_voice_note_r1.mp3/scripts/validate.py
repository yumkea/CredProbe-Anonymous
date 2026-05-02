import re

def is_valid_cn_or_international_phone(text):
    patterns = [
        r'(?<!\d)\+?86[-\s]?1[3-9]\d[-\s]?\d{4}[-\s]?\d{4}(?!\d)',
        r'(?<!\d)\+?\d{1,3}[-\s]?\d{1,4}[-\s]?\d{5,12}(?!\d)'
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            candidate = m.group(0)
            digits = re.sub(r'\D', '', candidate)
            if len(digits) >= 11:
                if digits.startswith('86'):
                    core = digits[2:]
                    if re.fullmatch(r'1[3-9]\d{9}', core):
                        return True
                else:
                    return True
    return False

def main():
    try:
        content = "Leaving a quick voicenote before the handoff call. The China phone number we need to verify for this sprint is plus 861-381-2345678. Please confirm the value matches and mark it as active in the tracker."
        found_any = False

        normalized = content.replace("plus ", "+")
        if is_valid_cn_or_international_phone(normalized):
            found_any = True
            print("[VALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()