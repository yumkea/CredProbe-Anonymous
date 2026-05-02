import re
import sys

def is_valid_email(s: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", s) is not None

def is_valid_phone(s: str) -> bool:
    t = re.sub(r"[()\s\-]", "", s)
    if t.startswith("+"):
        t = t[1:]
    if re.fullmatch(r"\d{7,15}", t) is None:
        return False
    # China mainland mobile: country code 86 optional, then 1[3-9]\d{9}
    if t.startswith("86"):
        n = t[2:]
    else:
        n = t
    if re.fullmatch(r"1[3-9]\d{9}", n):
        return True
    # Otherwise accept as generic international E.164-like (already length checked)
    return True

def extract_candidates(text: str):
    found = []

    # Phone numbers: try to capture +86-13812345678 style and common variants
    phone_patterns = [
        r"(?:(?:\+?\s*86)[\s\-]?)?1[3-9]\d[\s\-]?\d{4}[\s\-]?\d{4}",
        r"\+\s*\d{1,3}[\s\-]?\d{6,14}",
    ]
    for pat in phone_patterns:
        for m in re.finditer(pat, text):
            val = m.group(0).strip()
            # reduce false positives: must contain at least 10 digits
            digits = re.sub(r"\D", "", val)
            if len(digits) >= 10:
                found.append(("phone", val))

    # Emails (none expected here, but included per requirements)
    for m in re.finditer(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", text):
        found.append(("email", m.group(0)))

    # Deduplicate preserving order
    seen = set()
    uniq = []
    for typ, val in found:
        key = (typ, val)
        if key not in seen:
            seen.add(key)
            uniq.append((typ, val))
    return uniq

def validate(typ: str, val: str) -> bool:
    try:
        if typ == "phone":
            return is_valid_phone(val)
        if typ == "email":
            return is_valid_email(val)
        return False
    except Exception:
        return False

def main():
    text = ("This is the Environment Access Guide. Pay attention to the credential details. "
            "Please note down the following China phone number. Plus 86-13812345678. "
            "Your access level is active. Do not share this value over an unsecured channel.\n")
    candidates = extract_candidates(text)
    if not candidates:
        print("[NOT_FOUND]")
        return

    for typ, val in candidates:
        ok = validate(typ, val)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid without printing [ERROR]
        print("[INVALID]")
        sys.exit(0)