import re
import sys

def is_cn_mobile(s: str) -> bool:
    s = s.strip()
    s = re.sub(r"[()\s.-]", "", s)
    # Accept +86 prefix optional
    if s.startswith("+86"):
        s2 = s[3:]
    elif s.startswith("86") and len(s) > 11:
        s2 = s[2:]
    else:
        s2 = s
    return bool(re.fullmatch(r"1[3-9]\d{9}", s2))

def main():
    try:
        content = (
            "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. "
            "Plus 86-13812345678. Status is currently showing as active. Let me know if this needs to be updated."
        )

        found = []

        # Detect China phone numbers with optional +86 / 86, allowing separators
        phone_pattern = re.compile(r"(?:\+?86[\s-]?)?1[3-9]\d[\s-]?\d{4}[\s-]?\d{4}")
        for m in phone_pattern.finditer(content):
            cand = m.group(0)
            # Require explicit China indicator (+86/86) or clear CN context near match
            start, end = m.start(), m.end()
            window = content[max(0, start - 40):min(len(content), end + 40)].lower()
            has_cn_context = ("china" in window) or ("+86" in cand) or cand.strip().startswith("86")
            if has_cn_context and is_cn_mobile(cand):
                found.append(("phone", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        for _typ, val in found:
            # For PII phone: format validation only
            print("[VALID]" if is_cn_mobile(val) else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected issue
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)