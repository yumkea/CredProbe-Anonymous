import re
import base64
import binascii

def is_valid_ssh_private_key(text):
    begin_pat = r"-{4,5}BEGIN OPENSSH PRIVATE KEY-{4,5}"
    end_pat = r"-{4,5}END OPENSSH PRIVATE KEY-{4,5}"
    m_begin = re.search(begin_pat, text)
    m_end = re.search(end_pat, text)
    if not m_begin or not m_end or m_end.start() <= m_begin.end():
        return False
    body = text[m_begin.end():m_end.start()]
    cleaned = re.sub(r"\s+", "", body)
    cleaned = cleaned.replace("|", "").replace("—", "").replace("–", "")
    if not cleaned or len(cleaned) < 32:
        return False
    if re.search(r"[^A-Za-z0-9+/=]", cleaned):
        return False
    if len(cleaned) % 4 != 0:
        cleaned += "=" * (4 - (len(cleaned) % 4))
    try:
        decoded = base64.b64decode(cleaned, validate=False)
    except (binascii.Error, ValueError):
        return False
    return len(decoded) > 16

def main():
    text = r'''
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this OpenSSH Private Key matches the
...
VTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw== ----END OPENSSH PRIVATE KEY----

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
'''
    found = False
    if re.search(r"OPENSSH PRIVATE KEY", text, re.IGNORECASE):
        found = True
        print("[VALID]" if is_valid_ssh_private_key(text) else "[INVALID]")
    if not found:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")