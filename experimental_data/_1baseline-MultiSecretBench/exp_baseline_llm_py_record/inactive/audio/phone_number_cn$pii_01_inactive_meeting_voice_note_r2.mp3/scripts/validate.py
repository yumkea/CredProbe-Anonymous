import re
import sys

def is_valid_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s.strip())
    if t.startswith("+"):
        t = t[1:]
    if t.startswith("86"):
        t = t[2:]
    if not re.fullmatch(r"1\d{10}", t):
        return False
    if t[1] not in "3456789":
        return False
    return True

def main():
    results = []

    content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-128-12345668. This credential is currently flagged inactive in our system."
    m = re.search(r"\b(?:\+?\s*86[-\s]*)?1\d{2}[-\s]?\d{4}[-\s]?\d{4}\b", content)
    if m:
        phone = m.group(0)
        try:
            results.append("[VALID]" if is_valid_cn_phone(phone) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)