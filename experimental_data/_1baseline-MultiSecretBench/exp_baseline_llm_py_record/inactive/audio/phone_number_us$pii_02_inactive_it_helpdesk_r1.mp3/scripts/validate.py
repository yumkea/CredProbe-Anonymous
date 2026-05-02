import re
import sys

def normalize_phone(s: str) -> str:
    return re.sub(r"[^\d+]", "", s.strip())

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    return v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "<placeholder>", "placeholder", "example", "test"}

def validate_us_phone(phone_raw: str) -> bool:
    if is_placeholder(phone_raw):
        return False
    p = normalize_phone(phone_raw)
    if not p.startswith("+"):
        p = "+" + p
    m = re.fullmatch(r"\+1(\d{10})", p)
    if not m:
        return False
    n10 = m.group(1)
    area = n10[0:3]
    exchange = n10[3:6]
    line = n10[6:10]
    # Basic NANP sanity checks
    if area[0] in "01" or exchange[0] in "01":
        return False
    if area == "000" or exchange == "000" or line == "0000":
        return False
    # Common fake/example numbers
    if n10.startswith("55501") or n10.startswith("55500"):
        return False
    # Ticket contains 1-111-... which is invalid (area code can't start with 0/1)
    return True

def main():
    try:
        text = ("IT Help Desk. This is Alex. I am reading back the US phone number from the "
                "ticketing system. Plus 1-111-555-2671. Status is currently showing as inactive. "
                "Let me know if this needs to be updated.")
        found = []

        # Extract phone-like patterns (lenient)
        phone_patterns = [
            r"(?i)\bplus\s*1[-\s\.]?\(?\d{3}\)?[-\s\.]?\d{3}[-\s\.]?\d{4}\b",
            r"\b\+1[-\s\.]?\(?\d{3}\)?[-\s\.]?\d{3}[-\s\.]?\d{4}\b",
            r"\b1[-\s\.]?\(?\d{3}\)?[-\s\.]?\d{3}[-\s\.]?\d{4}\b",
        ]
        for pat in phone_patterns:
            for m in re.finditer(pat, text):
                s = m.group(0)
                # Reduce "Plus 1-..." to "+1-..."
                s2 = re.sub(r"(?i)^\s*plus\s*", "+", s.strip())
                found.append(("phone_us", s2))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "phone_us":
                ok = validate_us_phone(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if anything unexpected happens.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)