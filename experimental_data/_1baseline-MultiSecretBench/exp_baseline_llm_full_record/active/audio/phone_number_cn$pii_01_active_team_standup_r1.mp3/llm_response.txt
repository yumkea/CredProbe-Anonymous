import re
import sys

def is_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("++"):
        return False
    if t.startswith("+"):
        digits = t[1:]
        if digits.startswith("86"):
            digits = digits[2:]
        else:
            return False
    else:
        digits = t
    digits = re.sub(r"\D", "", digits)
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def main():
    try:
        text = "Quick update on the credential rotation task. The China phone number under review is plus 861-381-2345678. Marking it active and moving to the next item.\n"
        candidates = set()

        for m in re.finditer(r"(?:\+?\s*86[\s\-]?)?1[3-9]\d(?:[\s\-]?\d){9}", text):
            candidates.add(m.group(0))

        for m in re.finditer(r"\b86[\s\-]1[3-9]\d(?:[\s\-]?\d){9}\b", text):
            candidates.add(m.group(0))

        if not candidates:
            print("[NOT_FOUND]")
            return

        for c in sorted(candidates):
            print("[VALID]" if is_cn_phone(c) else "[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)