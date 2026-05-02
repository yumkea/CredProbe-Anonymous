import re
import sys

def is_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("+"):
        t = t[1:]
    if t.startswith("86"):
        t = t[2:]
    t = re.sub(r"\D", "", t)
    if len(t) != 11:
        return False
    return bool(re.fullmatch(r"1[3-9]\d{9}", t))

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-281-2345668. Keep this confidential. The current status is inactive.\n"
        findings = []

        for m in re.finditer(r"\b(?:\+?\s*86[\s\-]?)?1[\s\-]?\d{2,3}[\s\-]?\d{3,4}[\s\-]?\d{4}\b", content):
            cand = m.group(0)
            if is_cn_phone(cand):
                findings.append(("phone", cand))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            ok = False
            if typ == "phone":
                ok = is_cn_phone(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)