import re
import sys

def is_valid_cn_or_international_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s.strip())
    if t.startswith("00"):
        t = "+" + t[2:]
    if not t.startswith("+"):
        return False
    digits = re.sub(r"\D", "", t)
    if len(digits) < 8 or len(digits) > 15:
        return False
    if digits.startswith("86"):
        national = digits[2:]
        if len(national) != 11:
            return False
        if not re.fullmatch(r"1[3-9]\d{9}", national):
            return False
        return True
    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The China phone number under review is plus 861-381-2345678. Marking it active and moving to the next item.\n"
        candidates = set()

        for m in re.finditer(r"(?:\+?\s*86[\s\-]?)?1[3-9]\d[\s\-]?\d{4}[\s\-]?\d{4}", text):
            candidates.add(m.group(0))

        for m in re.finditer(r"(?:plus\s*)?86[\s\-]1[3-9]\d[\s\-]?\d{4}[\s\-]?\d{4}", text, flags=re.IGNORECASE):
            candidates.add(m.group(0))

        results = []
        for c in sorted(candidates):
            raw = c
            raw = re.sub(r"^\s*plus\s*", "+", raw, flags=re.IGNORECASE)
            raw = raw.strip()
            if raw.startswith("86") and not raw.startswith("+"):
                raw = "+" + raw
            if is_valid_cn_or_international_phone(raw):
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