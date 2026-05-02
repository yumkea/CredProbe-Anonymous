import re, sys, json, base64, requests

TEXT = r'''const util = require("util");
const fs = require("fs-extra");
const {
  cmd
} = require("../lib/plugins");
const {
  formatp,
  TelegraPh,
  aitts,
  smd,
  prefix,
  runtime,
  Config,
  parsedJid,
  sleep,
  createUrl
} = require("../lib");
const axios = require("axios");
const fetch = require("node-fetch");
const os = require("os");
const speed = require("performance-now");
function _0x2a0d(_0x32de74, _0xce23fd) {
  const _0x3ffb1a = _0x2953();
  _0x2a0d = function (_0x151552, _0x18c062) {
    _0x151552 = _0x151552 - 233;
    let _0x5c396f = _0x3ffb1a[_0x151552];
    return _0x5c396f;
  };
  return _0x2a0d(_0x32de74, _0xce23fd);
}
function _0x2953() {
  const _0x4f0c10 = ["json", "choices", "2KTKIiW", "application/json", "chat", "http://api.brainshop.ai/get?bid=175685&key=Pg8Wu8mrDQjfr0uv&uid=[", "4017447FwUKbt", "2673069xtYnEg", "REMOVE_BG_KEY", "Bearer ", "image-alpha-001", "320668Kzvhym", "data", "then", "message", "1548910BYiCAA", "error in aiResponce : ", "119490ILpvcx", "system", "sender", "binary", "from", "log", "dalle", "https://api.remove.bg/v1.0/removebg", "567277OBjzQH", "length", "get", "POST", "stringify", "content", "512x512", "78qmNvDj", "https://api.openai.com/v1/images/generations", "Error While getting Ai responce ", "url", "catch", "]&msg=[", "split", "8yTiNwA", "You", "gpt", "1769427SEqioY"];
  _0x2953 = function () {
    return _0x4f0c10;
  };
  return _0x2953();
}
(async function Draw(_0x3ab488) {
  const _0x54c8a4 = await fetch("https://api-inference.huggingface.co/models/prompthero/openjourney-v2", {
    method: "POST",
    headers: {
      "content-type": "application/json",
      Authorization: "Bearer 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"
    },
    body: JSON.stringify({
      inputs: _0x3ab488
    })
  }).then(_0x5838c2 => _0x5838c2.blob());
  const _0x1c59a6 = await _0x54c8a4.arrayBuffer();
  return Buffer.from(_0x1c59a6);
}
'''
TIMEOUT = 5

PLACEHOLDER_RE = re.compile(r'^(?:x+|your[_-]?(?:api[_-]?)?key[_-]?here|changeme|todo|<placeholder>|example|test|null|none|undefined)$', re.I)

def safe_b64decode(s: str) -> bool:
    try:
        pad = '=' * (-len(s) % 4)
        base64.b64decode(s + pad, validate=True)
        return True
    except Exception:
        return False

def validate_hf_token(tok: str) -> str:
    try:
        if PLACEHOLDER_RE.match(tok.strip()):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_brainshop_key(key: str) -> str:
    try:
        if PLACEHOLDER_RE.match(key.strip()):
            return "[INVALID]"
        if not re.fullmatch(r"[A-Za-z0-9]{16,64}", key):
            return "[INVALID]"
        url = f"http://api.brainshop.ai/get?bid=175685&key={key}&uid=[audit]&msg=[hello]"
        r = requests.get(url, timeout=TIMEOUT)
        if r.status_code != 200:
            return "[INVALID]"
        try:
            j = r.json()
        except Exception:
            return "[INVALID]"
        if isinstance(j, dict) and ("cnt" in j or "message" in j):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Extract explicit HuggingFace token in Authorization header
    for m in re.finditer(r'Authorization:\s*"(?:Bearer\s+)?(hf_[A-Za-z0-9]{20,})"', TEXT):
        results.append(validate_hf_token(m.group(1)))

    # Extract Brainshop key from embedded URL
    for m in re.finditer(r'api\.brainshop\.ai/get\?bid=\d+&key=([A-Za-z0-9]{8,128})&uid=\[', TEXT):
        results.append(validate_brainshop_key(m.group(1)))

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; on any unexpected failure, mark as invalid for a single detected item if possible
        print("[INVALID]")
        sys.exit(0)