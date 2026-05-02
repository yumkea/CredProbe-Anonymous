import re
import requests

def validate_openai_key(token: str) -> str:
    try:
        if not token or len(token) < 20:
            return "[INVALID]"
        if token.lower() in {"xxx", "changeme", "your_api_key_here", "todo", "example", "test"}:
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        content = '''export const chatGptConfig = {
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
};'''
        openai_tokens = re.findall(r'(?<![A-Za-z0-9_])(sk-[A-Za-z0-9_\-]{20,})(?![A-Za-z0-9_])', content)
        for tok in openai_tokens:
            findings.append(validate_openai_key(tok))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")