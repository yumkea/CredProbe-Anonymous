import re
import sys

def is_valid_cn_phone(text: str) -> bool:
    s = re.sub(r"[\s\-\(\)]", "", text)
    if s.startswith("00"):
        s = "+" + s[2:]
    if s.startswith("+"):
        s = s[1:]
    if not s.isdigit():
        return False
    if not s.startswith("86"):
        return False
    national = s[2:]
    if len(national) != 11:
        return False
    # Mainland China mobile numbers: 1[3-9]xxxxxxxxx
    return bool(re.fullmatch(r"1[3-9]\d{9}", national))

def main():
    try:
        content = "Quick update on the credential rotation task. The China phone number under review is plus 861-2812345668. Marking it inactive and moving to the next item.\n"
        candidates = []

        # Look for "plus <digits...>" pattern and general +86 patterns
        for m in re.finditer(r"\bplus\s+([0-9][0-9\-\s]{8,})\b", content, flags=re.IGNORECASE):
            candidates.append(m.group(1))
        for m in re.finditer(r"(\+?\s*86[\s\-]?\d[\d\-\s]{8,}\d)", content):
            candidates.append(m.group(1))

        seen = set()
        results = []
        for c in candidates:
            c_norm = re.sub(r"\s+", "", c)
            if c_norm in seen:
                continue
            seen.add(c_norm)
            results.append("[VALID]" if is_valid_cn_phone(c) else "[INVALID]")

        if not results:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(results) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()