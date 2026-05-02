import re

def is_cn_phone(num: str) -> bool:
    s = re.sub(r"[^\d+]", "", num.strip())
    if s.startswith("+"):
        s = s[1:]
    if not s.startswith("86"):
        return False
    n = s[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", n))

def main():
    try:
        text = "Yesterday I validated the China phone number for staging. The value is plus 8612812345668. Which the system has flagged as inactive. Rotation is scheduled for end of sprint.\n"
        candidates = set()

        m = re.search(r"\bplus\s+(\d{11,15})\b", text, re.IGNORECASE)
        if m:
            candidates.add(m.group(1))

        for m in re.finditer(r"(?<!\d)(?:\+?86)?1[3-9]\d{9}(?!\d)", text):
            candidates.add(m.group(0))

        results_printed = 0
        for c in sorted(candidates):
            if is_cn_phone(c):
                print("[VALID]")
            else:
                print("[INVALID]")
            results_printed += 1

        if results_printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()