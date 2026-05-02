import re
import sys

def is_phone_cn_or_e164(s: str) -> bool:
    t = s.strip().replace(" ", "").replace("-", "")
    if t.startswith("plus"):
        t = "+" + t[4:]
    if not t.startswith("+"):
        return False
    if not re.fullmatch(r"\+\d{8,15}", t):
        return False
    if t.startswith("+86"):
        n = t[3:]
        if re.fullmatch(r"1[3-9]\d{9}", n):
            return True
        if 8 <= len(n) <= 13 and re.fullmatch(r"\d+", n):
            return True
        return False
    return True

def main():
    try:
        text = "Yesterday I validated the China phone number for staging. The value is plus 8612812345668. Which the system has flagged as inactive. Rotation is scheduled for end of sprint.\n"
        found = []

        m = re.search(r"\bplus\s*86\d{8,13}\b", text, flags=re.IGNORECASE)
        if m:
            raw = m.group(0)
            token = "+" + re.sub(r"(?i)\bplus\s*", "", raw).replace(" ", "")
            found.append(("phone", token))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "phone":
                    print("[VALID]" if is_phone_cn_or_e164(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)