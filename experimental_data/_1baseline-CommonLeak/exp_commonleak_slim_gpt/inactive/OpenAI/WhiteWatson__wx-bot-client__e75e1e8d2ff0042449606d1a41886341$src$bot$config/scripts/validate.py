import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    # Live validation: OpenAI Models endpoint
    try:
        if not isinstance(key, str) or is_placeholder(key):
            return False
        if not key.startswith("sk-") or len(key) < 20:
            return False
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # Prefer targeted extraction from APIKey fields, then fallback to sk- token pattern
    keys = []
    for m in re.finditer(r'APIKey\s*:\s*"([^"]+)"', text):
        keys.append(m.group(1))
    if not keys:
        for m in re.finditer(r'\b(sk-[A-Za-z0-9_\-]{10,})\b', text):
            keys.append(m.group(1))
    # de-dup preserve order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def main():
    try:
        file_text = r'''export const chatGptConfig = {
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
        found_any = False

        openai_keys = extract_openai_keys(file_text)
        for k in openai_keys:
            found_any = True
            ok = validate_openai_key_live(k, timeout=5.0)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not raise; print INVALID on script error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()