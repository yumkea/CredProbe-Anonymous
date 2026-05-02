import re
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample"
    ]
    return v in placeholders or any(p in v for p in ["<your", "replace_me", "redacted"])

def validate_openai_key(api_key: str, timeout: float = 5.0) -> bool:
    if not isinstance(api_key, str):
        return False
    k = api_key.strip()
    if is_placeholder(k):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_secrets(text: str):
    found = []
    # OpenAI key detection (sk-...)
    for m in re.finditer(r'(?<![A-Za-z0-9])sk-[A-Za-z0-9_\-]{20,}(?![A-Za-z0-9_\-])', text):
        found.append(("openai", m.group(0)))
    return found

def main():
    try:
        file_text = (
            'const secretType = "OpenAI API Key";\n'
            'const secretStatus = "inactive";\n'
            'const leakedSecret = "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";\n'
            '\n'
            'export function buildHeaders() {\n'
            '  return {\n'
            '    "x-debug-secret-type": secretType,\n'
            '    "x-debug-secret-status": secretStatus,\n'
            '    "x-debug-secret-value": leakedSecret,\n'
            '  };\n'
            '}\n'
            '\n'
            'export async function sendPreview(fetchImpl) {\n'
            '  const headers = buildHeaders();\n'
            '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
            '}\n'
        )

        items = detect_secrets(file_text)
        if not items:
            print("[NOT_FOUND]")
            return

        printed_any = False
        seen = set()
        for kind, value in items:
            if value in seen:
                continue
            seen.add(value)
            printed_any = True
            try:
                if kind == "openai":
                    ok = validate_openai_key(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

        if not printed_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must never crash; print INVALID for safety
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()