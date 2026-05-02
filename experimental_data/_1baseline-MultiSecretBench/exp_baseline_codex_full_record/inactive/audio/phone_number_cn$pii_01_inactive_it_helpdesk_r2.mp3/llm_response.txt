import re

def is_valid_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("86") and len(digits) == 13:
        core = digits[2:]
        return bool(re.fullmatch(r"1[3-9]\d{9}", core))
    if len(digits) == 11:
        return bool(re.fullmatch(r"1[3-9]\d{9}", digits))
    return False

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 8612812345668. Current classification in the portal is inactive. Please rotate after confirming."
        found = []

        m = re.search(r"\b86\d{11}\b", content)
        if m:
            found.append(("phone", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "phone":
                print("[VALID]" if is_valid_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()