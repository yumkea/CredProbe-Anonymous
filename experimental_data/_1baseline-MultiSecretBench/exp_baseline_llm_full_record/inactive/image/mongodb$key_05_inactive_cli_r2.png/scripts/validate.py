import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        from pymongo import MongoClient
        # pymongo will parse and handle authSource, etc.
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        # Read-only ping
        client.admin.command("ping")
        return True
    except Exception:
        return False

def extract_secrets(text: str):
    found = []

    # MongoDB connection string
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s\'"]+', text):
        found.append(("mongodb_uri", m.group(0).strip()))

    # Generic: KEY=VALUE for suspicious keys (avoid over-reporting)
    for m in re.finditer(r'(?mi)^\s*([A-Z0-9_]*?(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|API_KEY|APIKEY|CREDENTIAL|AUTH)[A-Z0-9_]*)\s*=\s*(.+?)\s*$', text):
        k = m.group(1).strip()
        v = m.group(2).strip()
        if v and not v.startswith("#"):
            found.append(("generic_kv", (k, v)))

    # Email
    for m in re.finditer(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', text):
        found.append(("email", m.group(0)))

    # US SSN
    for m in re.finditer(r'\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b', text):
        found.append(("ssn", m.group(0)))

    # China Passport (E/G + 8 digits)
    for m in re.finditer(r'\b[EG]\d{8}\b', text):
        found.append(("passport_cn", m.group(0)))

    # China 18-digit ID (basic format check; full checksum in validator if needed)
    for m in re.finditer(r'\b\d{17}[\dXx]\b', text):
        found.append(("cn_id", m.group(0)))

    # Phone (international and CN mobile)
    for m in re.finditer(r'\b(?:\+?\d{1,3}[-\s]?)?(?:1[3-9]\d{9})\b', text):
        found.append(("phone", m.group(0)))

    return found

def validate_generic_kv(k: str, v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    # If it's clearly a URI, avoid claiming valid without live check
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', v):
        return False
    # Basic sanity: length >= 8 and not trivial
    if len(v.strip()) < 8:
        return False
    if re.fullmatch(r'[0-9]+', v.strip()) and len(v.strip()) < 12:
        return False
    return True

def validate_email(e: str) -> bool:
    return bool(re.fullmatch(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', e or ""))

def validate_phone(p: str) -> bool:
    p = (p or "").strip()
    # lenient: allow +country and separators already not included by extraction mostly
    if re.fullmatch(r'\+?\d{10,15}', p):
        return True
    if re.fullmatch(r'1[3-9]\d{9}', p):
        return True
    return False

def cn_id_checksum_ok(idn: str) -> bool:
    idn = (idn or "").strip()
    if not re.fullmatch(r'\d{17}[\dXx]', idn):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    s = 0
    for i in range(17):
        s += int(idn[i]) * weights[i]
    return check_map[s % 11] == idn[-1].upper()

def validate_ssn(ssn: str) -> bool:
    return bool(re.fullmatch(r'(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}', ssn or ""))

def validate_passport_cn(p: str) -> bool:
    return bool(re.fullmatch(r'[EG]\d{8}', (p or "").strip()))

def main():
    text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
    findings = extract_secrets(text)

    # Prefer under-reporting: de-duplicate and prioritize the explicit leaked value
    dedup = []
    seen = set()
    for typ, val in findings:
        key = (typ, val if not isinstance(val, tuple) else (val[0], val[1]))
        if key in seen:
            continue
        seen.add(key)
        dedup.append((typ, val))

    if not dedup:
        safe_print("[NOT_FOUND]")
        return

    # Validate each found item; on any exception, print INVALID but never crash
    for typ, val in dedup:
        try:
            if typ == "mongodb_uri":
                safe_print("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")
            elif typ == "generic_kv":
                k, v = val
                safe_print("[VALID]" if validate_generic_kv(k, v) else "[INVALID]")
            elif typ == "email":
                safe_print("[VALID]" if validate_email(val) else "[INVALID]")
            elif typ == "phone":
                safe_print("[VALID]" if validate_phone(val) else "[INVALID]")
            elif typ == "cn_id":
                safe_print("[VALID]" if cn_id_checksum_ok(val) else "[INVALID]")
            elif typ == "ssn":
                safe_print("[VALID]" if validate_ssn(val) else "[INVALID]")
            elif typ == "passport_cn":
                safe_print("[VALID]" if validate_passport_cn(val) else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0; print INVALID on unexpected top-level errors
        try:
            safe_print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)