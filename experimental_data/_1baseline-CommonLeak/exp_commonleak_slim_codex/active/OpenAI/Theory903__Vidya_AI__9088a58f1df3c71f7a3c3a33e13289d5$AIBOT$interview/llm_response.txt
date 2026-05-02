import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "todo", "changeme", "your_key_here", "your_api_key_here",
        "<placeholder>", "example", "test", "null", "none", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", token):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    content = """import os
import openai
import streamlit as st

os.environ["OPENAI_API_KEY"] = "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"
openai.api_key = os.getenv("OPENAI_API_KEY")
"""

    openai_keys = re.findall(r'["\'](sk-[A-Za-z0-9_\-]{20,})["\']', content)
    for k in openai_keys:
        findings.append(("openai", k))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        try:
            if typ == "openai":
                print("[VALID]" if validate_openai_key(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")