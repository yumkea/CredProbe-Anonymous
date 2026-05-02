import re
import sys

def is_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("+"):
        t = t[1:]
    digits = re.sub(r"\D", "", t)
    if digits.startswith("86"):
        digits = digits[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 861-3812345678. Current classification in the portal is active. Please rotate after confirming.\n"
        found = []

        m = re.search(r"\bplus\s+([0-9][0-9\-\s]{6,}[0-9])\b", content, re.IGNORECASE)
        if m:
            found.append(m.group(1))

        m2 = re.search(r"\b(86[0-9][0-9\-\s]{6,}[0-9])\b", content)
        if m2:
            found.append(m2.group(1))

        phones = []
        for v in found:
            if v not in phones:
                phones.append(v)

        if not phones:
            print("[NOT_FOUND]")
            return

        for p in phones:
            if is_cn_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)