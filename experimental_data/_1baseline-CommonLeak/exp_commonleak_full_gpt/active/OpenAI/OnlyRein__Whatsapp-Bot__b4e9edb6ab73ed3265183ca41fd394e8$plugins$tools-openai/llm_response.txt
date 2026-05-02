import re
import json
import base64
import requests

def validate_openai_key(key: str) -> bool:
    try:
        if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
            return False
        url = "https://api.openai.com/v1/models"
        r = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def find_openai_keys(text: str):
    # Avoid overmatching: require sk- followed by allowed chars, typical length.
    pat = re.compile(r"(?<![A-Za-z0-9_])sk-[A-Za-z0-9._-]{20,300}(?![A-Za-z0-9_])")
    return list(dict.fromkeys(pat.findall(text)))

def main():
    file_text = """import { Configuration, OpenAIApi } from "openai";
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
    keys = find_openai_keys(file_text)
    for k in keys:
        findings.append(("openai_api_key", k))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "openai_api_key":
                ok = validate_openai_key(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for safety
        print("[INVALID]")