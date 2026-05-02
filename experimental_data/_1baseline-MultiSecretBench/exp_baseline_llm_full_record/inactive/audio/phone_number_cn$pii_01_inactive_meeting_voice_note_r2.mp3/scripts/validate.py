import re
import sys

def is_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("+"):
        t = t[1:]
    if t.startswith("86"):
        t = t[2:]
    if t.startswith("0"):
        t = t.lstrip("0")
    return bool(re.fullmatch(r"1[3-9]\d{9}", t))

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-128-12345668. This credential is currently flagged inactive in our system."
        candidates = set()

        for m in re.finditer(r"(?:\+?\s*86[-\s]?)?1[3-9]\d(?:[-\s]?\d){9}", content):
            candidates.add(m.group(0).strip())

        if not candidates:
            print("[NOT_FOUND]")
            return

        for c in sorted(candidates):
            print("[VALID]" if is_cn_phone(c) else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)