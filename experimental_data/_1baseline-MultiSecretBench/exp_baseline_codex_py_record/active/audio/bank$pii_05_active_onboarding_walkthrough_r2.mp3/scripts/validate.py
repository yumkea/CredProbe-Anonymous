import re

def luhn_check(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if not (16 <= len(digits) <= 19):
        return False
    total = 0
    reverse_digits = digits[::-1]
    for i, ch in enumerate(reverse_digits):
        n = ord(ch) - ord('0')
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0

def main():
    try:
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following bank card number. 378,282,246,310,005. Your access level is active. Do not share this value over an unsecured channel."
        candidates = re.findall(r'(?<!\d)(?:\d[\d,\-\s]{10,25}\d)(?!\d)', text)
        found = False
        for c in candidates:
            if luhn_check(c):
                found = True
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()