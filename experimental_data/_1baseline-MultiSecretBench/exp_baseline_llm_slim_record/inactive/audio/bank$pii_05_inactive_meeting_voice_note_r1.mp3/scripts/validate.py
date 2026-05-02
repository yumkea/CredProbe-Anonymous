import re
import sys

def luhn_check(num: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num):
        return False
    total = 0
    rev = num[::-1]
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
        text = ("Leaving a quick voice note before the handoff call. The bank card number we need to verify "
                "for this sprint is 378282246310006. Please confirm the value matches and mark it as inactive in "
                "the tracker.\n")

        found_results = []

        candidates = set(re.findall(r"\b\d{16,19}\b", text))
        for c in sorted(candidates):
            if luhn_check(c):
                found_results.append("[VALID]")
            else:
                found_results.append("[INVALID]")

        if not found_results:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(found_results) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()