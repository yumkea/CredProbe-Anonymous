import re
import sys
import base64
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your password", "your_password", "yourpass", "your token", "your_token",
        "todo", "tbd", "xxx", "xxxxx", "example", "sample", "<placeholder>", "placeholder", "testtoken"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or u.port is None:
            return False
        if u.username is None or u.password is None:
            return False
        if is_placeholder(u.username) or is_placeholder(u.password):
            return False
        if len(u.username) < 1 or len(u.password) < 1:
            return False

        # Live validation: TCP connect to host:port (no HTTP request required for basic auth format)
        host = u.hostname
        port = int(u.port)
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def validate_email(email: str) -> bool:
    email = email.strip()
    if len(email) > 254:
        return False
    return re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", email) is not None

def validate_phone(phone: str) -> bool:
    p = re.sub(r"[^\d+]", "", phone.strip())
    if re.fullmatch(r"\+?[1-9]\d{7,14}", p):
        return True
    if re.fullmatch(r"1[3-9]\d{9}", p):
        return True
    return False

def validate_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn.strip())
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or area == "666" or area.startswith("9"):
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def luhn_ok(num: str) -> bool:
    s = re.sub(r"\D", "", num)
    if not (16 <= len(s) <= 19):
        return False
    total = 0
    alt = False
    for ch in reversed(s):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0

def main():
    try:
        text = (
            "Environment Access Onboarding Guide\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: HTTP Basic Auth URL\n"
            "Status Label: active\n"
            "Exact Credential: http://testuser:TestPass123!@219.223.206.186:11451\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        findings = []

        # HTTP Basic Auth URL (explicit in text)
        m = re.search(r"Exact Credential:\s*(https?://[^\s]+)", text)
        if m:
            findings.append(("basic_auth_url", m.group(1).strip()))

        # Conservative extra detections (unlikely here, but required generally)
        # Emails
        for em in set(re.findall(r"\b[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\b", text)):
            findings.append(("email", em))

        # Phones (conservative)
        for ph in set(re.findall(r"(?:\+?\d[\d\-\s]{7,}\d)", text)):
            ph_clean = re.sub(r"[^\d+]", "", ph)
            if len(re.sub(r"\D", "", ph_clean)) >= 8:
                findings.append(("phone", ph))

        # SSN
        for ssn in set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)):
            findings.append(("ssn", ssn))

        # Card numbers (16-19 digits, with separators)
        for cn in set(re.findall(r"\b(?:\d[ -]?){16,19}\b", text)):
            if re.search(r"\d", cn):
                findings.append(("card", cn))

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for t, v in findings:
            key = (t, v)
            if key not in seen:
                seen.add(key)
                uniq.append((t, v))
        findings = uniq

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for typ, val in findings:
            ok = False
            try:
                if typ == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                elif typ == "email":
                    ok = validate_email(val)
                elif typ == "phone":
                    ok = validate_phone(val)
                elif typ == "ssn":
                    ok = validate_ssn(val)
                elif typ == "card":
                    ok = luhn_ok(val)
                else:
                    ok = False
            except Exception:
                ok = False
            safe_print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; per requirements print INVALID on any unexpected error
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()