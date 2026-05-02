import re
import requests

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "sample", "dummy", "none", "null", "undefined"
    }
    return p in placeholders or "your_" in p or "replace" in p

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []
    m = re.search(r'openai_api_key\s*=\s*"([^"]+)"', text)
    if m:
        found.append(("openai", m.group(1)))
    return found

if __name__ == "__main__":
    file_content = """import pandas as pd
import requests
import openai
import tkinter as tk

openai_api_key = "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"
openai.api_key = openai_api_key
sdw2023_api_url = "https://sdw-2023-prd.up.railway.app"
"""
    try:
        items = extract_secrets(file_content)
        if not items:
            print("[NOT_FOUND]")
        else:
            for typ, val in items:
                if typ == "openai":
                    print(validate_openai_key(val))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")