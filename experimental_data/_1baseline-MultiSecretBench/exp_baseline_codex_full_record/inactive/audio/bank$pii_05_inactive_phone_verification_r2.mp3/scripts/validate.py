import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the bank card number. 378,282,246,310,006. Please confirm this matches your records. The account is currently inactive."
        found_labels = []

        candidates = re.findall(r'(?:\d[\s,\-]*){13,19}', text)
        for c in candidates:
            num = re.sub(r'\D', '', c)
            if 13 <= len(num) <= 19:
                if luhn_check(num):
                    found_labels.append("[VALID]")
                else:
                    found_labels.append("[INVALID]")

        if not found_labels:
            print("[NOT_FOUND]")
        else:
            for label in found_labels:
                print(label)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()