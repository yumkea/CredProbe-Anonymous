import re
import json
import base64
import requests

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", num_str or ""):
        return False
    total = 0
    rev = num_str[::-1]
    for i, ch in enumerate(rev):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "test", "dummy", "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "<", ">", "replace_me", "replace-me"]):
        return True
    return False

def safe_print_label(label: str):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def main():
    findings = []

    text = "Hi, you have reached the IT support line. For ticket resolution, the bank card number has been set to 378282246310006. Current classification in the portal is inactive. Please rotate after confirming.\n"

    # Card number detection (conservative: only explicit "card number" context or standalone long digit with nearby keywords)
    card_candidates = []
    for m in re.finditer(r"\b(\d{13,19})\b", text):
        num = m.group(1)
        left = text[max(0, m.start()-40):m.start()].lower()
        right = text[m.end():min(len(text), m.end()+40)].lower()
        ctx = left + right
        if any(k in ctx for k in ["card", "bank card", "card number", "银行卡", "卡号"]):
            card_candidates.append(num)

    # De-duplicate
    seen = set()
    card_candidates_unique = []
    for c in card_candidates:
        if c not in seen:
            seen.add(c)
            card_candidates_unique.append(c)

    for card in card_candidates_unique:
        if is_placeholder(card):
            findings.append(("card_number", card, False))
        else:
            findings.append(("card_number", card, luhn_check(card)))

    if not findings:
        safe_print_label("[NOT_FOUND]")
        return

    for _, _, ok in findings:
        safe_print_label("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result
        safe_print_label("[INVALID]")