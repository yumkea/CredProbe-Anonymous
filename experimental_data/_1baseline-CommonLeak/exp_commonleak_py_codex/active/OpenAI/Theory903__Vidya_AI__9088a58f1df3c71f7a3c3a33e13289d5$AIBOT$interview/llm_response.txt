import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    low = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "your_api_key", "your_api_key_here"
    }
    return low in placeholders

def validate_openai_key(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", token):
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

def main():
    content = """import os
import openai
import streamlit as st

os.environ["OPENAI_API_KEY"] = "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"
openai.api_key = os.getenv("OPENAI_API_KEY")
"""
    findings = []

    openai_matches = re.findall(r'(?<![A-Za-z0-9_\-])(sk-[A-Za-z0-9_\-]{20,})', content)
    for t in openai_matches:
        findings.append(("openai", t))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "openai":
            print(validate_openai_key(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")