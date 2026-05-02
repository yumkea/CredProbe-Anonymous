import re
import requests

TOKENS = [
    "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",
    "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",
    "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",
    "2",
]

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none", "nil"}:
        return True
    if v in {"x", "xx", "xxx", "xxxx", "test", "example", "changeme", "todo"}:
        return True
    if re.fullmatch(r"[0-9]{1,3}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False

def validate_openai_key(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-"):
        return "[INVALID]"
    if len(token) < 20:
        return "[INVALID]"
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-\.]+", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []
    seen = set()
    for t in TOKENS:
        if t not in seen:
            seen.add(t)
            found.append(t)

    outputs = []
    for val in found:
        if val.startswith("sk-"):
            outputs.append(validate_openai_key(val))
        else:
            # generic secret-like value detected in "access" field; validate as placeholder/non-placeholder
            if is_placeholder(val) or len(val.strip()) < 8:
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID per instructions
        print("[INVALID]")