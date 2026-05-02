import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num_str):
        return False
    total = 0
    rev = num_str[::-1]
    for i, ch in enumerate(rev):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the bank card number. 378,282,246,310,005. Please confirm this matches your records. The account is currently active.\n"
        results = []

        m = re.search(r"\b(\d{3}(?:,\d{3}){4})\b", text)
        if m:
            digits = re.sub(r"[^\d]", "", m.group(1))
            results.append(luhn_check(digits))

        if not results:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in results:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()