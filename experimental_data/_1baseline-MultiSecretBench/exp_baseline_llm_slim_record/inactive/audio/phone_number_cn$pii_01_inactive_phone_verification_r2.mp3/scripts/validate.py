import re
import sys

def is_valid_cn_mainland_mobile(num: str) -> bool:
    # Mainland China mobile: +86 optional, then 1[3-9] followed by 9 digits
    # Exclude obvious invalid prefixes like 128 (not assigned to mobile ranges)
    n = re.sub(r"[^\d+]", "", num)
    if n.startswith("+"):
        if not n.startswith("+86"):
            return False
        n = n[3:]
    elif n.startswith("86") and len(n) > 11:
        n = n[2:]
    if len(n) != 11:
        return False
    if not re.fullmatch(r"1[3-9]\d{9}", n):
        return False
    if n.startswith("128"):
        return False
    return True

def is_valid_international_e164(num: str) -> bool:
    # Basic E.164: + followed by 8-15 digits total
    n = re.sub(r"[^\d+]", "", num)
    if not n.startswith("+"):
        return False
    digits = n[1:]
    if not digits.isdigit():
        return False
    return 8 <= len(digits) <= 15

def main():
    try:
        text = ("Verification Officer. As part of our security check, I will read back the China phone number. "
                "Plus 86-12812345668. Please confirm this matches your records. The account is currently inactive.\n")

        found = []

        # Detect phone-like patterns with optional + and separators
        for m in re.finditer(r"(?:\+?\s*\d[\d\s\-]{6,}\d)", text):
            cand = m.group(0).strip()
            # Keep only those containing at least 8 digits
            digits = re.sub(r"\D", "", cand)
            if len(digits) < 8:
                continue

            # Prefer identifying explicit China "+86" mentions and validate accordingly
            if "+86" in cand.replace(" ", "") or cand.strip().startswith("+86") or cand.strip().startswith("86-") or cand.strip().startswith("86 "):
                found.append(("phone_cn", cand))
            else:
                # Could be international phone; still count as phone PII if E.164
                found.append(("phone_intl", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        # De-duplicate by normalized digits
        seen = set()
        for kind, cand in found:
            norm = re.sub(r"\D", "", cand)
            if norm in seen:
                continue
            seen.add(norm)

            if kind == "phone_cn":
                ok = is_valid_cn_mainland_mobile(cand)
            else:
                ok = is_valid_international_e164(cand)

            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)