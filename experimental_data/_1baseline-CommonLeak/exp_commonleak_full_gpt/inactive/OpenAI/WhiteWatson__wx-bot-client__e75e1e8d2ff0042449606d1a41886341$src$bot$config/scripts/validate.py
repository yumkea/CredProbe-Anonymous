import re
import sys
import requests

FILE_TEXT = r'''export const chatGptConfig = {
  APIKey: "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",
  temperature: 1,
};

export const appPuppetList = {
  wechat: {
    puppet: "wechaty-puppet-official-account",
  },
  wecom: {
    puppet: "wechaty-plugin-wecom",
  },
};

export const setApiKey = (apiKey: string) => {
  chatGptConfig.APIKey = apiKey;
  console.log('APIKey 更新成功');
};
'''

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>",
        "placeholder", "test", "dummy", "replace_me", "redacted"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key_live(token: str) -> bool:
    # Live validation against OpenAI models endpoint
    # 200 => valid; 401/403 => invalid; other => treat invalid (conservative)
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # Prefer under-reporting: only accept explicit string literals assigned to APIKey-like fields
    keys = []
    # Match: APIKey: "sk-...."
    for m in re.finditer(r'\bAPIKey\s*:\s*"(?P<k>sk-[^"\r\n]+)"', text):
        keys.append(m.group("k"))
    # Also match: API_KEY / OPENAI_API_KEY patterns if present
    for m in re.finditer(r'\b(?:OPENAI_)?API_?KEY\b\s*[:=]\s*"(?P<k>sk-[^"\r\n]+)"', text):
        keys.append(m.group("k"))
    # Deduplicate while preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def main():
    try:
        findings = []

        openai_keys = extract_openai_keys(FILE_TEXT)
        for k in openai_keys:
            findings.append(("openai_key", k))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            try:
                if is_placeholder(val) or len(val.strip()) < 20:
                    sys.stdout.write("[INVALID]\n")
                    continue

                if kind == "openai_key":
                    # Basic format gate before network
                    if not re.match(r'^sk-[A-Za-z0-9_\-]{20,}$', val):
                        sys.stdout.write("[INVALID]\n")
                        continue
                    ok = validate_openai_key_live(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must never crash
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()