import re

def is_hf_token(token: str) -> bool:
    return bool(re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token))

def main():
    findings = []
    content_tokens = [
        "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",
    ]
    for t in content_tokens:
        if is_hf_token(t):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")
    if findings:
        for f in findings:
            print(f)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")