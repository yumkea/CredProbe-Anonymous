import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(key: str) -> str:
    try:
        if not key or is_placeholder(key):
            return "[INVALID]"
        if not key.startswith("sk-"):
            return "[INVALID]"
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = '''import pandas as pd
import requests
import openai
import tkinter as tk

openai_api_key = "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"
openai.api_key = openai_api_key
sdw2023_api_url = "https://sdw-2023-prd.up.railway.app"
'''
    key_matches = re.findall(r'openai_api_key\s*=\s*"([^"]+)"', content)
    for k in key_matches:
        findings.append(validate_openai_key(k))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(r)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")