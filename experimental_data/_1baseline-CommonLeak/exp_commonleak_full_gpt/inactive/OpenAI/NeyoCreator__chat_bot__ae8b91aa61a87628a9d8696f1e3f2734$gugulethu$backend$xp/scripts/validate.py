import re
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or len(key) < 20:
        return False
    if is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    content = r'''import { Configuration, OpenAIApi } from "openai";


export async function call_api(){
  const configuration = new Configuration({
    apiKey: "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",
  });
  const openai = new OpenAIApi(configuration);
  
  const completion = await openai.createCompletion({
    model: "text-davinci-002",
    prompt: "Hello world",
  });
  console.log(completion.data.choices[0].text);
  console.log("yes")
}
'''

    # Extract OpenAI key literals
    for m in re.finditer(r'apiKey\s*:\s*"([^"]+)"', content):
        findings.append(("openai", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "openai":
                ok = validate_openai_key(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    main()