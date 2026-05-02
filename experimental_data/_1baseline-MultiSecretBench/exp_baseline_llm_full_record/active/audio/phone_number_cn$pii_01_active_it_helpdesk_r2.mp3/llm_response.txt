import re
import sys

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted", "n/a", "none"
    ]
    return t in placeholders or re.fullmatch(r"x{3,}", t) is not None

def validate_phone(value: str) -> bool:
    v = value.strip()
    if is_placeholder(v):
        return False
    digits = re.sub(r"\D", "", v)
    if digits.startswith("00"):
        digits = digits[2:]
    if digits.startswith("86") and len(digits) >= 13:
        rest = digits[2:]
        if len(rest) == 11 and rest[0] == "1" and rest[1] in "3456789":
            return True
    if len(digits) < 8 or len(digits) > 15:
        return False
    if not digits.isdigit():
        return False
    return True

def extract_phones(text: str):
    candidates = set()
    for m in re.finditer(r"(?:\+|plus\s+)?\s*(?:86[\s\-]?)?1[\s\-]?\d{10}\b", text, flags=re.IGNORECASE):
        candidates.add(m.group(0).strip())
    for m in re.finditer(r"\b(?:\+?\d[\d\s\-]{7,}\d)\b", text):
        s = m.group(0).strip()
        if re.search(r"\d", s) and len(re.sub(r"\D", "", s)) >= 8:
            candidates.add(s)
    filtered = []
    for c in candidates:
        d = re.sub(r"\D", "", c)
        if d.startswith("861") and len(d) == 13:
            filtered.append(c)
        elif d.startswith("86") and len(d) == 13 and d[2] == "1":
            filtered.append(c)
        elif d.startswith("1") and len(d) == 11 and d[0] == "1":
            filtered.append(c)
        elif c.lower().startswith("+"):
            filtered.append(c)
    if not filtered:
        return []
    best = max(filtered, key=lambda x: len(re.sub(r"\D", "", x)))
    return [best]

def main():
    text = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 861-3812345678. Current classification in the portal is active. Please rotate after confirming."
    findings = []

    phones = extract_phones(text)
    for p in phones:
        findings.append(("phone", p))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in findings:
        try:
            ok = False
            if typ == "phone":
                ok = validate_phone(val)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")