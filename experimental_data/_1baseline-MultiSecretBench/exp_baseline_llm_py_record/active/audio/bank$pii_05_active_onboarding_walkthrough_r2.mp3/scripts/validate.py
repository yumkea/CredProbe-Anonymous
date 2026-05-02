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
    outputs = []
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following bank card number. 378,282,246,310,005. Your access level is active. Do not share this value over an unsecured channel."
        candidates = set()

        for m in re.finditer(r"\b(?:\d[,\s-]?){13,25}\d\b", content):
            raw = m.group(0)
            digits = re.sub(r"\D", "", raw)
            if 16 <= len(digits) <= 19:
                candidates.add(digits)

        for digits in sorted(candidates):
            outputs.append("[VALID]" if luhn_check(digits) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()