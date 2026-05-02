import re
import sys
import requests

TIMEOUT = 5

def validate_openai_key(key: str) -> bool:
    try:
        if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
            return False
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = r"""import { Configuration, OpenAIApi } from "openai";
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
        found_any = False
        printed = 0

        # OpenAI token detection (sk-...)
        for m in re.finditer(r"(?<![A-Za-z0-9_-])(sk-[A-Za-z0-9_\-]{10,})", content):
            found_any = True
            key = m.group(1)
            ok = validate_openai_key(key)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            printed += 1

        if not found_any or printed == 0:
            sys.stdout.write("[NOT_FOUND]\n")

    except Exception:
        # Must not crash; on any unexpected error print INVALID (but only if something was expected).
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()