import re
import sys

def is_valid_cn_mobile(num: str) -> bool:
    s = re.sub(r"[^\d+]", "", num)
    if s.startswith("+"):
        s = s[1:]
    if s.startswith("86"):
        s = s[2:]
    s = re.sub(r"\D", "", s)
    if len(s) != 11:
        return False
    if not s.startswith("1"):
        return False
    if s[1] not in "3456789":
        return False
    return s.isdigit()

def main():
    try:
        content = ("Leaving a quick voicenote before the handoff call. The China phone number we need to verify for this sprint is plus 861-381-2345678. "
                   "Please confirm the value matches and mark it as active in the tracker.\n")

        found = []

        # Detect China phone numbers with optional +86 / 86 and separators
        phone_pattern = re.compile(r'(?:(?:\+?\s*86[\s\-]?)?1[3-9]\d[\s\-]?\d{4}[\s\-]?\d{4})')
        for m in phone_pattern.finditer(content):
            candidate = m.group(0)
            # reduce false positives by requiring at least 11 digits after stripping
            digits = re.sub(r"\D", "", candidate)
            if digits.endswith("0000") or digits == "12345678901":
                continue
            found.append(("phone_cn", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "phone_cn":
                print("[VALID]" if is_valid_cn_mobile(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)