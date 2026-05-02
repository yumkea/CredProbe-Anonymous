import re
import sys

def luhn_check(number: str) -> bool:
    if not number.isdigit():
        return False
    total = 0
    reverse_digits = number[::-1]
    for i, ch in enumerate(reverse_digits):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Support agent, could you please confirm your bank card number for account verification? The value we have on record is 378282246310006. Is that correct?\n"
        # Detect potential card numbers (16-19 digits) and also AmEx 15 digits
        candidates = set(re.findall(r'(?<!\d)(\d{15,19})(?!\d)', text))
        outputs = []
        for cand in sorted(candidates):
            # Basic sanity: avoid obvious repeated-digit junk
            if len(set(cand)) == 1:
                outputs.append("[INVALID]")
                continue
            outputs.append("[VALID]" if luhn_check(cand) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()