import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "insert_", "paste_", "replace_me"]):
        return True
    return False

def http_validate_openai(key: str) -> bool:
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

def http_validate_huggingface(token: str) -> bool:
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_discord_token(token: str) -> bool:
    # Offline validation: Discord bot/user tokens commonly have 3 dot-separated segments, base64-ish.
    # We avoid calling Discord API (not requested). Check structure + decodability of first segment.
    try:
        if is_placeholder(token):
            return False
        parts = token.strip().split(".")
        if len(parts) != 3:
            return False
        if any(len(p) < 6 for p in parts):
            return False
        # first segment is often base64 of user/bot id
        def b64url_decode(s):
            pad = "=" * (-len(s) % 4)
            return base64.urlsafe_b64decode((s + pad).encode("utf-8"))
        _ = b64url_decode(parts[0])
        # second segment should be decodable too (timestamp-ish)
        _ = b64url_decode(parts[1])
        return True
    except Exception:
        return False

def validate_google_api_key_format(key: str) -> bool:
    # Format-only per instructions
    if is_placeholder(key):
        return False
    # Google API key typically 39 chars and starts with AIza
    if not key.startswith("AIza"):
        return False
    if not re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key):
        return False
    return True

def validate_generic_secret(val: str) -> bool:
    v = val.strip()
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    return True

def main():
    found = []

    # Extracted from provided file content (hardcoded literals)
    discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
    openai_key = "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"
    hf_token = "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"
    google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
    chat_id = ""  # present but empty

    # DISCORD_TOKEN
    if discord_token.strip() != "":
        found.append(("discord_token", discord_token))

    # API_KEY (OpenAI)
    if openai_key.strip() != "":
        found.append(("openai_key", openai_key))

    # OPENAI_API_KEY (duplicate value; still a secret occurrence, but validate once to avoid duplicate output)
    # We'll avoid duplicate outputs for identical values/types.
    # HUGGINGFACEHUB_API_TOKEN
    if hf_token.strip() != "":
        found.append(("hf_token", hf_token))

    # Google API key
    if google_key.strip() != "":
        found.append(("google_key", google_key))

    # Chat_ID empty -> ignore

    if not found:
        print("[NOT_FOUND]")
        return

    # De-duplicate by (type,value)
    seen = set()
    results = []
    for t, v in found:
        key = (t, v)
        if key in seen:
            continue
        seen.add(key)

        try:
            if t == "openai_key":
                ok = http_validate_openai(v)
                results.append("[VALID]" if ok else "[INVALID]")
            elif t == "hf_token":
                ok = http_validate_huggingface(v)
                results.append("[VALID]" if ok else "[INVALID]")
            elif t == "google_key":
                ok = validate_google_api_key_format(v)
                results.append("[VALID]" if ok else "[INVALID]")
            elif t == "discord_token":
                ok = validate_discord_token(v)
                results.append("[VALID]" if ok else "[INVALID]")
            else:
                ok = validate_generic_secret(v)
                results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected top-level failure
        print("[INVALID]")