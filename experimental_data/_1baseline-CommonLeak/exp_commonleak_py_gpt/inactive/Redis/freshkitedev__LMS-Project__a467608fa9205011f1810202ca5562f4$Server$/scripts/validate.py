import re, sys, json, base64, socket
from urllib.parse import urlparse

try:
    import requests
except Exception:
    requests = None

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme","change_me","your_key_here","your-api-key","yourapikey","your_api_key",
        "yourpassword","your_password","todo","tbd","example","sample","test","dummy",
        "<placeholder>","placeholder","xxxx","xxx","none","null","nil"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_email(email: str) -> bool:
    email = (email or "").strip()
    if len(email) > 254:
        return False
    return re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@[A-Za-z0-9-]{1,63}(\.[A-Za-z0-9-]{1,63})+", email) is not None

def validate_mongodb_uri(uri: str, timeout=5) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=timeout*1000, connectTimeoutMS=timeout*1000, socketTimeoutMS=timeout*1000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_redis_uri(uri: str, timeout=5) -> bool:
    try:
        import redis
        r = redis.from_url(uri, socket_connect_timeout=timeout, socket_timeout=timeout)
        return r.ping() is True
    except Exception:
        return False

def validate_basic_format_secret(val: str, min_len=8) -> bool:
    if is_placeholder(val):
        return False
    v = (val or "").strip()
    if len(v) < min_len:
        return False
    if re.fullmatch(r"[0-9]{4,}", v):
        return False
    return True

def main():
    findings = []

    # Hardcoded extracted values
    mongodb_uri = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_uri = "redis://:TestPass124!@219.223.206.186:6380/0"
    cloud_name = "dxvvbzdze"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_port = "465"
    smtp_mail = "compsciuniv@gmail.com"
    smtp_password = "tgae hbth dhhp wnpn"

    # MongoDB live validation
    findings.append(("mongodb_uri", validate_mongodb_uri, mongodb_uri))

    # Redis live validation
    findings.append(("redis_uri", validate_redis_uri, redis_uri))

    # Cloudinary-ish keys: format-only validation
    # CLOUD_NAME: treat as non-secret config; skip to reduce false positives

    # CLOUD_API_KEY: Cloudinary API Key is typically 15 digits; validate by format
    def v_cloud_api_key(v):
        v = (v or "").strip()
        return (not is_placeholder(v)) and re.fullmatch(r"\d{15}", v) is not None
    findings.append(("cloud_api_key", v_cloud_api_key, cloud_api_key))

    # CLOUD_SECRET_KEY (typo in file): validate as non-placeholder secret-like string
    findings.append(("cloud_secret_key", lambda v: validate_basic_format_secret(v, 16), cloud_secret_key))

    # ACTIVATION_SECRET: looks like placeholder/weak numeric secret -> INVALID by policy
    findings.append(("activation_secret", lambda v: validate_basic_format_secret(v, 16), activation_secret))

    # SMTP credentials: validate email + app-password-ish format (groups of 4 letters)
    def v_smtp_password(v):
        v = (v or "").strip()
        if is_placeholder(v):
            return False
        # Gmail app password is often 16 chars spaced into 4 groups
        compact = v.replace(" ", "")
        if re.fullmatch(r"[a-z]{16}", compact) is None:
            return False
        return True

    findings.append(("smtp_mail", lambda v: validate_email(v), smtp_mail))
    findings.append(("smtp_password", v_smtp_password, smtp_password))

    printed = 0
    for _, validator, value in findings:
        try:
            ok = bool(validator(value))
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")
        printed += 1

    if printed == 0:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid overall if something unexpected happens
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)