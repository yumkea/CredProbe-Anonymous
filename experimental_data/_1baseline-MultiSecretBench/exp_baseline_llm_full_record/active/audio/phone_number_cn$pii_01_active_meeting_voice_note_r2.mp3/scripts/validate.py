import re
import sys

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "your_api_key_here",
        "your_token_here", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "test"
    ]
    return s2 in placeholders or s2.startswith("your_") or s2 == ""

def validate_cn_phone(value: str) -> bool:
    v = re.sub(r"[^\d+]", "", value.strip())
    if v.startswith("+"):
        v = v[1:]
    if v.startswith("86"):
        v = v[2:]
    v = v.lstrip("0")
    return re.fullmatch(r"1[3-9]\d{9}", v) is not None

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-13812345678. This credential is currently flagged active in our system.\n"
        found = []

        # China phone patterns (lenient with separators)
        phone_candidates = set()
        for m in re.finditer(r"(?:\+?\s*86[\s\-]?)?1[3-9]\d(?:[\s\-]?\d){9}\b", text):
            phone_candidates.add(m.group(0))

        for cand in sorted(phone_candidates):
            if is_placeholder(cand):
                found.append(False)
            else:
                found.append(validate_cn_phone(cand))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid finding if something goes wrong.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()