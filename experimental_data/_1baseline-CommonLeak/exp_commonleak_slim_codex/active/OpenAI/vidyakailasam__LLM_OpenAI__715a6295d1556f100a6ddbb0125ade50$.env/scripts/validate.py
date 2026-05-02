import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().strip("'").strip('"').lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_token(token: str) -> str:
    t = token.strip()
    if not t or is_placeholder(t):
        return "[INVALID]"
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", t):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        content = "kailasam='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'"
        findings = []

        m = re.search(r"kailasam\s*=\s*['\"]([^'\"]+)['\"]", content)
        if m:
            findings.append(("openai", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "openai":
                    print(validate_openai_token(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")