import re
import sys

PLACEHOLDERS = {
    "xxx", "xxxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "<placeholder>", "placeholder", "example", "test", "dummy", "none", "null"
}

def is_placeholder(s: str) -> bool:
    t = s.strip().strip('"').strip("'").lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", t):
        return True
    if "your_" in t and ("key" in t or "token" in t or "password" in t or "secret" in t):
        return True
    return False

def cn_id_check_digit(id17: str) -> str:
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    s = 0
    for i, ch in enumerate(id17):
        s += int(ch) * weights[i]
    return mapping[s % 11]

def validate_cn_id(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    id17 = id18[:17]
    cd = id18[-1].upper()
    if cd != cn_id_check_digit(id17):
        return False
    # Basic date validity check: YYYYMMDD
    y = int(id18[6:10])
    m = int(id18[10:12])
    d = int(id18[12:14])
    if y < 1900 or y > 2100:
        return False
    if m < 1 or m > 12:
        return False
    if d < 1 or d > 31:
        return False
    return True

def detect_candidates(text: str):
    found = []

    # Look for a plausible CN 18-digit ID nearby "ID card number"
    # This file content is spoken digits with commas; normalize digits-only sequences.
    digits_only = re.sub(r"[^\dXx]", "", text)
    # Extract 18-length windows that match CN ID structure.
    for m in re.finditer(r"\d{17}[\dXx]", digits_only):
        cand = m.group(0)
        found.append(("cn_id", cand))

    return found

def main():
    try:
        content = (
            "IT Help Desk. This is Alex. I am reading back the ID card number from the ticketing system. 110,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,0"
        )

        candidates = detect_candidates(content)

        if not candidates:
            print("[NOT_FOUND]")
            return

        printed_any = False
        seen = set()
        for kind, value in candidates:
            if (kind, value) in seen:
                continue
            seen.add((kind, value))

            if is_placeholder(value):
                print("[INVALID]")
                printed_any = True
                continue

            if kind == "cn_id":
                if validate_cn_id(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
                printed_any = True
            else:
                print("[INVALID]")
                printed_any = True

        if not printed_any:
            print("[NOT_FOUND]")

    except Exception:
        # Must not crash; mark any unexpected failure as INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)