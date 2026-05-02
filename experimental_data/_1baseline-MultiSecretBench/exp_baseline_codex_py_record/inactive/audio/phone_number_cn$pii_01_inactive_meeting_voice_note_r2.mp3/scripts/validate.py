import re

def is_valid_cn_phone(text):
    s = re.sub(r"[^\d+]", "", text)
    if s.startswith("+86"):
        s = s[3:]
    elif s.startswith("86") and len(s) > 11:
        s = s[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", s))

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-128-12345668. This credential is currently flagged inactive in our system."
        matches = re.findall(r"(?:\+?\s*86[-\s]?)?1\d{2}[-\s]?\d{8}", content)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            if is_valid_cn_phone(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()