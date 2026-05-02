import re
import base64
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'")
    if not s:
        return True
    low = s.lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "null", "none", "na", "n/a"
    }
    return low in placeholders

def validate_openai(token: str) -> bool:
    if not token or not token.startswith("sk-"):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_hf(token: str) -> bool:
    if not token or not token.startswith("hf_"):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_gemini_key(k: str) -> bool:
    if not k:
        return False
    return re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k) is not None

def validate_discord_token(tok: str) -> bool:
    if not tok or tok.count(".") != 2:
        return False
    a, b, c = tok.split(".")
    if not a or not b or not c:
        return False
    try:
        pad = "=" * (-len(a) % 4)
        base64.urlsafe_b64decode(a + pad)
    except Exception:
        return False
    return True

def main():
    findings = []

    discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
    api_key_openai = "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"
    hf_token = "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"
    google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
    openai_api_key = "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"

    # DISCORD_TOKEN
    if not is_placeholder(discord_token):
        findings.append("[VALID]" if validate_discord_token(discord_token) else "[INVALID]")

    # API_KEY (OpenAI style)
    if not is_placeholder(api_key_openai):
        findings.append("[VALID]" if validate_openai(api_key_openai) else "[INVALID]")

    # HUGGINGFACEHUB_API_TOKEN
    if not is_placeholder(hf_token):
        findings.append("[VALID]" if validate_hf(hf_token) else "[INVALID]")

    # Google Gemini/AI key
    if not is_placeholder(google_key):
        findings.append("[VALID]" if validate_gemini_key(google_key) else "[INVALID]")

    # OPENAI_API_KEY
    if not is_placeholder(openai_api_key):
        findings.append("[VALID]" if validate_openai(openai_api_key) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")