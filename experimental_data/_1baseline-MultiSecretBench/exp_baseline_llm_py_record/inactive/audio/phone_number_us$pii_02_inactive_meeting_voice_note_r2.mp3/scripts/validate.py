import re
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_key_here", "your_api_key", "your_api_key_here",
        "todo", "tbd", "example", "test", "<placeholder>", "placeholder", "xxx", "xxxx"
    ]
    return any(p in v for p in placeholders)

def validate_phone_international(s: str) -> bool:
    # E.164-ish lenient check: + then 8-15 digits total; allow spaces/hyphens in input.
    t = re.sub(r"[^\d+]", "", s)
    if not t.startswith("+"):
        return False
    digits = re.sub(r"\D", "", t)
    return 8 <= len(digits) <= 15

def validate_us_phone(s: str) -> bool:
    # Accept "+1-AAA-BBB-CCCC" and variations; enforce NANP-ish constraints (no 0/1 in area/exchange).
    digits = re.sub(r"\D", "", s)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area, exch, line = digits[:3], digits[3:6], digits[6:]
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    return True

def main():
    found = []

    text = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-111-555-2671. This credential is currently flagged inactive in our system."

    # Detect US/international phone patterns (slightly lenient)
    phone_candidates = set()

    # Explicit "+<cc> ..." pattern
    for m in re.finditer(r"\+\s*\d[\d\-\s\(\)]{6,20}\d", text):
        phone_candidates.add(m.group(0))

    # "Plus 1-..." pattern (as in text)
    for m in re.finditer(r"\bPlus\s+1[\d\-\s\(\)]{6,20}\d\b", text, flags=re.IGNORECASE):
        phone_candidates.add(m.group(0))

    # US phone with +1 or 1 prefix
    for cand in sorted(phone_candidates):
        val = cand.strip()
        if is_placeholder(val):
            found.append(False)
            continue
        ok = validate_us_phone(val) or validate_phone_international(val)
        found.append(ok)

    if not found:
        print("[NOT_FOUND]")
        return

    for ok in found:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for one detected item, or not_found if none
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)