import re
import sys

def validate_cn_or_intl_phone(s: str) -> bool:
    s = s.strip()
    # Accept forms: +86XXXXXXXXXXX, plus 86XXXXXXXXXXX, +<cc><number>
    m = re.fullmatch(r'(?:\+|plus\s+)(\d{1,3})(\d{6,14})', s, flags=re.IGNORECASE)
    if not m:
        return False
    cc = m.group(1)
    national = m.group(2)
    # China mainland: country code 86 and 11-digit mobile starting with 1[3-9]
    if cc == "86":
        return bool(re.fullmatch(r'1[3-9]\d{9}', national))
    # Generic E.164-ish: total digits (cc+national) 8-15
    total = len(cc) + len(national)
    return 8 <= total <= 15

def main():
    try:
        content = "Support agent, could you please confirm your China phone number for account verification? The value we have on record is plus 8613812345678. Is that correct?\n"
        candidates = set()

        for m in re.finditer(r'\bplus\s+\d{8,17}\b', content, flags=re.IGNORECASE):
            candidates.add(m.group(0))

        for m in re.finditer(r'\+\d{8,17}\b', content):
            candidates.add(m.group(0))

        results = []
        for c in sorted(candidates):
            if validate_cn_or_intl_phone(c):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)