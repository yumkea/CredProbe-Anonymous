import re

PLACEHOLDERS = {
    "xxx", "your_key_here", "changeme", "change_me", "todo", "<placeholder>", "example", "test", "null", "none"
}

def normalize_number_text(s: str) -> str:
    return re.sub(r"[^\d]", "", s)

def is_valid_cn_id_18(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(id18[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return id18[-1].upper() == check

def main():
    try:
        content = """IT Help Desk. This is Alex. I am reading back the ID card number from the ticketing system. 110,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,0
"""
        found_any = False
        outputs = []

        # Detect China mainland 18-digit ID numbers (strict), including those separated by non-digits
        # The provided content contains a long sequence like "110,000,000,...", which is not an 18-digit CN ID.
        digit_stream = normalize_number_text(content)

        # Find any 18-length windows that could be CN ID (17 digits + digit/X)
        # We only search within the original content for actual 18-digit-ish tokens, not arbitrary windows,
        # to avoid false positives on long digit streams. Extract candidates from text with separators.
        candidates = set()

        # Candidates: patterns with digits and optional separators; attempt to reconstruct to 18 chars.
        for m in re.finditer(r"(?:\d[\s,\-]*){17}[\dXx]", content):
            raw = m.group(0)
            compact = re.sub(r"[\s,\-]", "", raw)
            if len(compact) == 18:
                candidates.add(compact)

        # Also consider direct 18-digit tokens
        for m in re.finditer(r"\b\d{17}[\dXx]\b", content):
            candidates.add(m.group(0))

        for cand in candidates:
            found_any = True
            if is_valid_cn_id_18(cand):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; treat as invalid finding if any, else not found
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()