import re

def is_valid_us_like_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1") and len(digits) == 11:
        core = digits[1:]
    elif len(digits) == 10:
        core = digits
    else:
        return False
    if core[0] in ("0", "1") or core[3] in ("0", "1"):
        return False
    return True

def main():
    try:
        content = "Quick update on the credential rotation task. The US phone number under review is plus 141-555-52671. Marking it active and moving to the next item."
        found_labels = []

        phone_candidates = re.findall(r'(\+?\d[\d\-\s\(\)]{7,}\d)', content)
        for p in phone_candidates:
            found_labels.append("[VALID]" if is_valid_us_like_phone(p) else "[INVALID]")

        if not found_labels:
            print("[NOT_FOUND]")
        else:
            for label in found_labels:
                print(label)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()