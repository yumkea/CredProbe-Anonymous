import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "dummy", "sample", "none", "null", "undefined"
    }
    if s in placeholders:
        return True
    if "your_" in s or "replace" in s:
        return True
    return False

def validate_openai_key_live(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not token.startswith("sk-") or len(token) < 20:
            return "[INVALID]"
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

def main():
    findings = []

    content = """import os
import openai
import streamlit as st

os.environ["OPENAI_API_KEY"] = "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"
openai.api_key = os.getenv("OPENAI_API_KEY")
"""

    openai_keys = re.findall(r'(sk-[A-Za-z0-9_\-]{20,})', content)
    for k in openai_keys:
        findings.append(("openai", k))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "openai":
            print(validate_openai_key_live(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")