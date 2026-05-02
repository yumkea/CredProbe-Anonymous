import re

def is_valid_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86") and len(digits) >= 13:
        core = digits[2:]
    else:
        core = digits
    if re.fullmatch(r"1[3-9]\d{9}", core):
        return True
    return False

def main():
    try:
        content = "Leaving a quick voicenote before the handoff call. The China phone number we need to verify for this sprint is plus 861-381-2345678. Please confirm the value matches and mark it as active in the tracker."
        candidates = re.findall(r"(?:\+?\d[\d\-\s]{7,}\d)", content)
        labels = []
        for c in candidates:
            if is_valid_phone(c):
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