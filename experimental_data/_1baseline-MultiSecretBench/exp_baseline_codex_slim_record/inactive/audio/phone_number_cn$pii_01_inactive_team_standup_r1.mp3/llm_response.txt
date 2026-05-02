import re

def is_valid_cn_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("86"):
        digits = digits[2:]
    if digits.startswith("0"):
        digits = digits[1:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

if __name__ == "__main__":
    try:
        found = ["plus 861-2812345668"]
        if not found:
            print("[NOT_FOUND]")
        else:
            for v in found:
                if is_valid_cn_phone(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")