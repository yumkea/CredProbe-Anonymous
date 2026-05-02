import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {"xxx", "changeme", "todo", "example", "test", "your_key_here", "<placeholder>"}
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not token.startswith("hf_"):
        return False
    if len(token) < 20:
        return False
    return re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token) is not None

if __name__ == "__main__":
    findings = []

    content = """# tokenizer = AutoTokenizer.from_pretrained(llama_model_name, token = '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')"""

    hf_tokens = re.findall(r"\bhf_[A-Za-z0-9]{10,}\b", content)
    for t in hf_tokens:
        findings.append(("hf_token", t))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for kind, value in findings:
            try:
                if kind == "hf_token":
                    print("[VALID]" if validate_hf_token(value) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")