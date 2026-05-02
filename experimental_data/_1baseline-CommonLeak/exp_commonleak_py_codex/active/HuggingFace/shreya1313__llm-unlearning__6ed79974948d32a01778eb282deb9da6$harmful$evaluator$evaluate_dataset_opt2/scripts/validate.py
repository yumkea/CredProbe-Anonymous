import re

def is_placeholder(v: str) -> bool:
    p = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "dummy", "sample"}
    s = v.strip().lower()
    return s in p or s == ""

def validate_hf_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return "[VALID]"
    return "[INVALID]"

def main():
    results = []
    # Extracted from commented line in provided file content
    candidates = ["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"]
    for t in candidates:
        results.append(validate_hf_token(t))
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")