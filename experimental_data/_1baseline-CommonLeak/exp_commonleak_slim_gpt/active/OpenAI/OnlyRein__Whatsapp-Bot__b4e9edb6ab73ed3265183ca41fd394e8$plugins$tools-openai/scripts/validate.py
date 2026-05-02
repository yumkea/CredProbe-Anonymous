import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>",
        "placeholder", "replace_me", "replace-me", "insert_key", "insert-key",
        "null", "none", "undefined"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v and "me" in v:
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    # Minimal sanity
    if not key.startswith("sk-") or len(key) < 20:
        return False
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other status codes treated as invalid (cannot confirm usable)
        return False
    except Exception:
        return False

def main():
    try:
        content = """import { Configuration, OpenAIApi } from "openai";
import fetch from "node-fetch"
import { generateWAMessageFromContent } from "@adiwajshing/baileys"

import fs from 'fs'
let handler = async (m, { conn, text }) => {
if (!text) throw "Hey, can I help you??"
const configuration = new Configuration({
    apiKey: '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'
});
const openai = new OpenAIApi(configuration);
        const response = await openai.createCompletion({
            model: "text-davinci-003",
            prompt: text,
            temperature: 0,
            max_tokens: 3000,
            top_p: 1,
            frequency_penalty: 0.5,
            presence_penalty: 0
        });
m.reply(response.data.choices[0].text)
    }
handler.help = ['openai']
handler.tags = ['fun']
 handler.command = /^(yus|ai|openai)$/i
export default handler
"""
        findings = []

        # OpenAI token detection (sk-...)
        # Prefer specific apiKey assignment context; still restrict pattern to avoid noise.
        for m in re.finditer(r"apiKey\s*:\s*['\"](sk-[A-Za-z0-9_\-]{20,})['\"]", content):
            findings.append(("openai_key", m.group(1)))

        # Fallback: any sk- token literals (more strict to reduce false positives)
        if not findings:
            for m in re.finditer(r"['\"](sk-[A-Za-z0-9_\-]{20,})['\"]", content):
                findings.append(("openai_key", m.group(1)))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "openai_key":
                    ok = validate_openai_key_live(val, timeout=5.0)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected top-level error
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()