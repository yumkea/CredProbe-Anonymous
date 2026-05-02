import re
import sys

def luhn_check(number: str) -> bool:
    if not number.isdigit():
        return False
    n = len(number)
    if n < 16 or n > 19:
        return False
    total = 0
    parity = n % 2
    for i, ch in enumerate(number):
        d = ord(ch) - 48
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    text = (
        "This is the Environment Access Guide. Pay attention to the credential details. "
        "Please note down the following bank card number. 378,282,246,310,005. "
        "Your access level is active. Do not share this value over an unsecured channel.\n"
    )

    outputs = []

    try:
        m = re.search(r"\b(\d{3}(?:,\d{3}){4,6})\b", text)
        if m:
            raw = m.group(1)
            digits = re.sub(r"\D", "", raw)
            if luhn_check(digits):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)