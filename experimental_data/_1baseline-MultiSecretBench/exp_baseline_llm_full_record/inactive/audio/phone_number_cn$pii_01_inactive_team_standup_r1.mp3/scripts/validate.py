import re
import sys

def is_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("+"):
        t = t[1:]
    # Expect E.164 with China country code 86 and 11-digit mobile starting with 1[3-9]
    if not t.startswith("86"):
        return False
    n = t[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", n))

def main():
    try:
        text = "Quick update on the credential rotation task. The China phone number under review is plus 861-2812345668. Marking it inactive and moving to the next item.\n"
        candidates = set()
        for m in re.finditer(r"(?:\+?\s*86[\s\-]?\d[\d\s\-]{6,}\d)", text, re.IGNORECASE):
            candidates.add(m.group(0).strip())
        results = []
        for c in sorted(candidates):
            results.append("[VALID]" if is_cn_phone(c) else "[INVALID]")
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