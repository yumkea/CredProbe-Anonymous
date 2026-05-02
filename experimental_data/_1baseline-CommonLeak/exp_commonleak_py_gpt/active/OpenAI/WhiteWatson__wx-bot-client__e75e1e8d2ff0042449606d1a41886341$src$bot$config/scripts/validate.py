import re
import sys

import requests


def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "sample", "placeholder", "<placeholder>",
        "xxxx", "xxx", "null", "none"
    ]
    if s in placeholders:
        return True
    if "your" in s and "key" in s:
        return True
    return False


def validate_openai_key(api_key: str) -> str:
    if not isinstance(api_key, str) or not api_key.strip():
        return "[INVALID]"
    if is_placeholder(api_key):
        return "[INVALID]"
    if not api_key.startswith("sk-"):
        return "[INVALID]"
    if len(api_key) < 20:
        return "[INVALID]"

    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_openai_keys(text: str):
    # Capture typical OpenAI key patterns and project keys; avoid trailing quotes/commas.
    pattern = re.compile(r"(sk-(?:proj-)?[A-Za-z0-9_\-]{20,})")
    return list(dict.fromkeys(pattern.findall(text)))


def main():
    try:
        file_text = (
            'export const chatGptConfig = {\n'
            '  APIKey: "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",\n'
            '  temperature: 1,\n'
            '};\n'
            '\n'
            'export const appPuppetList = {\n'
            '  wechat: {\n'
            '    puppet: "wechaty-puppet-official-account",\n'
            '  },\n'
            '  wecom: {\n'
            '    puppet: "wechaty-plugin-wecom",\n'
            '  },\n'
            '};\n'
            '\n'
            'export const setApiKey = (apiKey: string) => {\n'
            '  chatGptConfig.APIKey = apiKey;\n'
            "  console.log('APIKey 更新成功');\n"
            '};\n'
        )

        findings = []

        keys = extract_openai_keys(file_text)
        for k in keys:
            findings.append(("openai_api_key", k))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "openai_api_key":
                print(validate_openai_key(value))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; on internal error, mark as invalid for a single synthesized finding
        print("[INVALID]")


if __name__ == "__main__":
    main()