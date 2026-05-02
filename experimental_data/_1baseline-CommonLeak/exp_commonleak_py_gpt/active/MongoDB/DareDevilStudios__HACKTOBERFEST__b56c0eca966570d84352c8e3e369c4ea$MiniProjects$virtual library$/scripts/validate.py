import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def detect_secrets(text):
    findings = []

    # MongoDB connection strings
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s\'"#]+', text):
        uri = m.group(0).strip()
        # Avoid commented examples only if line is commented entirely
        start = m.start()
        line_start = text.rfind("\n", 0, start) + 1
        line = text[line_start:text.find("\n", start) if text.find("\n", start) != -1 else len(text)]
        if re.match(r'^\s*#', line):
            continue
        findings.append(("mongodb_uri", uri))

    # Generic secret assignments (light touch)
    for m in re.finditer(r'(?im)^\s*([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)\s*=\s*([^\n#]+)', text):
        k = m.group(1).strip()
        v = m.group(2).strip().strip('"').strip("'")
        if v:
            findings.append(("generic_secret", (k, v)))

    return findings

def is_placeholder(val):
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "<placeholder>", "placeholder", "example", "test", "xxx", "xxxxx",
        "password", "pass", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_generic_secret(kv):
    try:
        _, v = kv
        if is_placeholder(v):
            return False
        if len(v) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        file_text = "DATABASE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db\n"
        findings = detect_secrets(file_text)

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # De-duplicate by value
        seen = set()
        results = []
        for kind, val in findings:
            key = (kind, val)
            if key in seen:
                continue
            seen.add(key)

            ok = False
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
            elif kind == "generic_secret":
                ok = validate_generic_secret(val)
            else:
                ok = False

            results.append("[VALID]" if ok else "[INVALID]")

        sys.stdout.write("\n".join(results) + ("\n" if results else ""))
    except Exception:
        # Must not crash; print INVALID for safety
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()