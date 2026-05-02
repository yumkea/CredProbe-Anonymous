import re

def is_valid_us_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[:3]
    exchange = digits[3:6]
    subscriber = digits[6:]
    if area[0] in "01" or exchange[0] in "01":
        return False
    if area == "555" and subscriber.startswith("01"):
        return False
    return True

def main():
    try:
        found = []
        content_value = "plus 141-555-52671"
        if re.search(r"\+?\d[\d\-\s]{7,}\d", content_value):
            found.append(content_value)

        if not found:
            print("[NOT_FOUND]")
            return

        for v in found:
            if is_valid_us_phone(v):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()