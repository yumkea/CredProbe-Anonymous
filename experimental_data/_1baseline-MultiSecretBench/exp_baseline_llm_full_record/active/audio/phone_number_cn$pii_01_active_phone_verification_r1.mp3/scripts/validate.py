import re
import sys

def is_cn_mobile_e164(s: str) -> bool:
    # E.164 for China mobile: +86 followed by 11 digits starting with 1[3-9]
    return bool(re.fullmatch(r"\+?86(1[3-9]\d{9})", s))

def main():
    try:
        text = "Support agent, could you please confirm your China phone number for account verification? The value we have on record is plus 8613812345678. Is that correct?\n"
        found = []

        # Detect "plus 86..." and normalize
        m = re.search(r"\bplus\s+86\s*(\d{11})\b", text, re.IGNORECASE)
        if m:
            found.append("+86" + m.group(1))

        # Also detect direct +8613...
        for m2 in re.finditer(r"\b\+?86\s*(1[3-9]\d{9})\b", text):
            found.append("+86" + m2.group(1))

        # De-duplicate
        found = list(dict.fromkeys(found))

        if not found:
            print("[NOT_FOUND]")
            return

        for ph in found:
            print("[VALID]" if is_cn_mobile_e164(ph) else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding state
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)