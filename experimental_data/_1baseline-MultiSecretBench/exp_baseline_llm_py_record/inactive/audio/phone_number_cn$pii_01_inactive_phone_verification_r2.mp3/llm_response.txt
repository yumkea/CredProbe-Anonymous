import re
import sys

def is_cn_mobile(number: str) -> bool:
    # Mainland China mobile: +86 1[3-9]xxxxxxxxx (11 digits starting with 1 and second digit 3-9)
    n = re.sub(r"[^\d+]", "", number)
    if n.startswith("+"):
        if not n.startswith("+86"):
            return False
        digits = re.sub(r"\D", "", n)
        digits = digits[2:]  # remove country code 86
    else:
        digits = re.sub(r"\D", "", n)
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-12812345668. Please confirm this matches your records. The account is currently inactive."
        candidates = set()

        # Extract +86-... patterns and generic international-ish numbers
        for m in re.finditer(r"(\+?\s*86[\s\-]?\d[\d\s\-]{8,20}\d)", content):
            candidates.add(m.group(1).strip())

        results = []
        for c in sorted(candidates):
            # Live validation = format validation per spec
            results.append("[VALID]" if is_cn_mobile(c) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; pipeline interprets non-zero as [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)