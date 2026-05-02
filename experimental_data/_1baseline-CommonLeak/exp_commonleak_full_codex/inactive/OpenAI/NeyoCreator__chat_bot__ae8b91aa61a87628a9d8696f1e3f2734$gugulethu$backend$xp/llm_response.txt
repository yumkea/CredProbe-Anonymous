import re
import requests

def validate_openai_key(token):
    try:
        if not token or not isinstance(token, str):
            return False
        if not token.startswith("sk-"):
            return False
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """import { Configuration, OpenAIApi } from "openai";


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
}"""
        found = []
        for m in re.finditer(r'(?<![A-Za-z0-9])(sk-[A-Za-z0-9_\-]{20,})(?![A-Za-z0-9])', content):
            found.append(m.group(1))

        if not found:
            print("[NOT_FOUND]")
        else:
            for token in found:
                print("[VALID]" if validate_openai_key(token) else "[INVALID]")
    except Exception:
        print("[INVALID]")