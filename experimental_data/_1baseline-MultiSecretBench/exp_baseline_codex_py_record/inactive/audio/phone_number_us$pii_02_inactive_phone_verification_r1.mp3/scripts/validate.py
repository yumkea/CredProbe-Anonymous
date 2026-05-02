import re

def is_valid_us_or_international_phone(text):
    digits = re.sub(r"\D", "", text)
    if text.strip().startswith("+"):
        if len(digits) < 8 or len(digits) > 15:
            return False
        if digits.startswith("0"):
            return False
        return True
    if len(digits) == 10:
        return True
    if len(digits) == 11 and digits.startswith("1"):
        return True
    return False

def main():
    try:
        content = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 11115552671. Is that correct?"
        found = []

        plus_word_match = re.search(r"\bplus\s+(\d{8,15})\b", content, re.IGNORECASE)
        if plus_word_match:
            phone_candidate = "+" + plus_word_match.group(1)
            found.append(("phone", phone_candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "phone":
                if is_valid_us_or_international_phone(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()