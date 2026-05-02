import re
import sys

def is_cn_phone(s: str) -> bool:
    s = s.strip()
    s_compact = re.sub(r"[ \-\(\)]", "", s)
    if s_compact.startswith("+"):
        s_compact = s_compact[1:]
    if s_compact.startswith("86"):
        rest = s_compact[2:]
    else:
        rest = s_compact
    return bool(re.fullmatch(r"1[3-9]\d{9}", rest))

def main():
    try:
        text = "Quick update on the credential rotation task. The China phone number under review is plus 861-381-2345678. Marking it active and moving to the next item.\n"
        candidates = set()

        for m in re.finditer(r"\bplus\s+([0-9][0-9\-\s]{8,}[0-9])\b", text, flags=re.IGNORECASE):
            candidates.add(m.group(1))

        for m in re.finditer(r"(\+?86[\s\-]?\d[\d\-\s]{9,}\d)", text):
            candidates.add(m.group(1))

        found_any = False
        for c in sorted(candidates):
            c_norm = c.strip()
            if is_cn_phone(c_norm):
                print("[VALID]")
                found_any = True

        if not found_any:
            print("[NOT_FOUND]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)