import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key", "your_api_key_here", "dummy", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(token: str) -> str:
    try:
        if not token or not token.startswith("sk-") or len(token) < 20:
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """import os
import openai
import streamlit as st

os.environ["OPENAI_API_KEY"] = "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"
openai.api_key = os.getenv("OPENAI_API_KEY")
"""

    openai_keys = re.findall(r'sk-[A-Za-z0-9_\-]{20,}', content)
    for k in openai_keys:
        findings.append(validate_openai_key(k))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            if f in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(f)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")