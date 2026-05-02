import re
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "xxx", "xxxx", "your_key_here", "changeme", "change_me", "todo",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    ]
    return v in placeholders or any(p in v for p in ["your_", "change", "placeholder", "example"])

def normalize_phone(s: str) -> str:
    return re.sub(r"[^\d+]", "", s)

def validate_cn_or_international_phone(raw: str) -> bool:
    if not raw or is_placeholder(raw):
        return False
    s = normalize_phone(raw)

    # Normalize "00" international prefix to "+"
    if s.startswith("00"):
        s = "+" + s[2:]

    # E.164-ish: + followed by 7-15 digits
    if s.startswith("+"):
        if not re.fullmatch(r"\+\d{7,15}", s):
            return False
        # China mainland mobile: +86 followed by 11 digits starting with 1[3-9]
        if s.startswith("+86"):
            rest = s[3:]
            if re.fullmatch(r"1[3-9]\d{9}", rest):
                return True
            # Also accept some China numbers (including landline-like) as lenient PII detection
            if re.fullmatch(r"\d{7,13}", rest):
                return True
        return True

    # Without "+": accept China mobile 11 digits
    if re.fullmatch(r"1[3-9]\d{9}", s):
        return True

    return False

def extract_candidates(text: str):
    cands = []

    # explicit patterns for phone mentions around "+", "86", digits and separators
    # Keep lenient but try to avoid grabbing very short digit runs.
    patterns = [
        r"(?:\+?\s*86[\s\-]?)?(?:\d[\s\-]?){10,14}\d",  # long digit sequences, possibly with 86
        r"\+\s*\d(?:[\s\-]?\d){6,20}\d",                # +<digits> with separators
    ]
    for pat in patterns:
        for m in re.finditer(pat, text):
            cand = m.group(0)
            # filter out mostly-space noise
            digits = re.sub(r"\D", "", cand)
            if len(digits) >= 10:
                cands.append(cand.strip())

    # de-duplicate preserving order
    seen = set()
    out = []
    for c in cands:
        k = normalize_phone(c)
        if k not in seen:
            seen.add(k)
            out.append(c)
    return out

def main():
    try:
        file_text = (
            "Support agent, could you please confirm your China phone number for account verification? "
            "The value we have on record is plus 861 281 2345668. Is that correct?"
        )

        candidates = extract_candidates(file_text)

        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        any_printed = False
        for cand in candidates:
            ok = validate_cn_or_international_phone(cand)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            any_printed = True

        if not any_printed:
            sys.stdout.write("[NOT_FOUND]\n")

    except Exception:
        # Must not crash; mark as invalid
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()