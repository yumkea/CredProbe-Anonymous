import re

def is_valid_international_phone(text):
    digits = re.sub(r"\D", "", text)
    if text.strip().startswith("+"):
        if 8 <= len(digits) <= 15:
            return True
    return False

if __name__ == "__main__":
    try:
        content = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 11115552671. Is that correct?"
        found = []

        # Detect explicit international style with '+' present in text context ("plus 11115552671")
        m = re.search(r"\bplus\s+(\d{8,15})\b", content, re.IGNORECASE)
        if m:
            phone = "+" + m.group(1)
            found.append(("phone", phone))

        if not found:
            print("[NOT_FOUND]")
        else:
            for typ, val in found:
                if typ == "phone":
                    print("[VALID]" if is_valid_international_phone(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")