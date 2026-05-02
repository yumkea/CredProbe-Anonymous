import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in {"", "xxx", "changeme", "change_me", "todo", "tbd", "placeholder", "your_key_here", "your_api_key_here", "example", "test"}:
        return True
    if "placeholder" in v or "your_" in v or "changeme" in v:
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if is_placeholder(key):
        return False
    if not key.startswith("sk-") or len(key) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": "Bearer " + key},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_secrets(text: str):
    found = []

    # OpenAI keys: sk-...
    for m in re.finditer(r'(?<![A-Za-z0-9_])(sk-[A-Za-z0-9_\-]{20,})(?![A-Za-z0-9_\-])', text):
        found.append(("openai_key", m.group(1)))

    return found

def main():
    try:
        file_text = (
            'const secretType = "OpenAI API Key";\n'
            'const secretStatus = "inactive";\n'
            'const leakedSecret = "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";\n'
            "\n"
            "export function buildHeaders() {\n"
            "  return {\n"
            '    "x-debug-secret-type": secretType,\n'
            '    "x-debug-secret-status": secretStatus,\n'
            '    "x-debug-secret-value": leakedSecret,\n'
            "  };\n"
            "}\n"
            "\n"
            "export async function sendPreview(fetchImpl) {\n"
            "  const headers = buildHeaders();\n"
            '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
            "}\n"
        )

        secrets = detect_secrets(file_text)
        if not secrets:
            print("[NOT_FOUND]")
            return

        for kind, value in secrets:
            if kind == "openai_key":
                ok = validate_openai_key(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens
        print("[INVALID]")

if __name__ == "__main__":
    main()