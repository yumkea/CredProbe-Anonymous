import re
import sys

def is_cn_mobile(num: str) -> bool:
    s = re.sub(r"[^\d+]", "", num)
    s = re.sub(r"^\+?86", "", s)
    return bool(re.fullmatch(r"1[3-9]\d{9}", s))

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-13812345678. Please confirm this matches your records. The account is currently active.\n"
        found = []

        # Phone numbers (China mainland mobile and international forms)
        # Capture +86-13812345678, +8613812345678, 86-13812345678, etc.
        phone_candidates = set()
        for m in re.finditer(r"(?<!\d)(?:\+?\s*86[\s\-]*)?1[3-9]\d[\s\-]?\d{4}[\s\-]?\d{4}(?!\d)", text):
            phone_candidates.add(m.group(0))

        for cand in phone_candidates:
            found.append(("phone", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "phone":
                print("[VALID]" if is_cn_mobile(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; label as invalid per detected item or not found if none
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)