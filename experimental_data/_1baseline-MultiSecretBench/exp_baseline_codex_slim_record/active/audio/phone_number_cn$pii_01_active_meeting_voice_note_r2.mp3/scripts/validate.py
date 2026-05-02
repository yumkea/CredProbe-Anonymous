import re

def is_valid_cn_phone(text):
    s = re.sub(r"[^\d+]", "", text)
    if s.startswith("+86"):
        num = s[3:]
    elif s.startswith("86") and len(s) >= 13:
        num = s[2:]
    else:
        num = s
    return bool(re.fullmatch(r"1[3-9]\d{9}", num))

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-13812345678. This credential is currently flagged active in our system."
        candidates = re.findall(r"(?:\+?\d[\d\-\s]{8,}\d)", content)
        results = []
        for c in candidates:
            if is_valid_cn_phone(c):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()