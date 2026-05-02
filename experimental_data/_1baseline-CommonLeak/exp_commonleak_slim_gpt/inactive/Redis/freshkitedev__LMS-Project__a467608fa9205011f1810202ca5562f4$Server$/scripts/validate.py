import re, json, base64, socket
from urllib.parse import urlparse
import requests

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "xxxx",
        "<placeholder>", "placeholder", "example", "test", "demo", "sample",
        "password", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key_here", "your-api-key", "yourapikey", "your api key"]):
        return True
    return False

def validate_email(email: str) -> bool:
    email = email.strip()
    if len(email) > 254:
        return False
    pat = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")
    return bool(pat.match(email))

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None:
            return False
        # If password present, any non-empty ok for format purposes
        if p.password is None or p.password == "":
            return False
        if not p.path or p.path == "/":
            return False
        return True
    except Exception:
        return False

def validate_redis_uri_connect(uri: str, timeout=5.0) -> bool:
    try:
        import redis
        r = redis.Redis.from_url(uri, socket_timeout=timeout, socket_connect_timeout=timeout, retry_on_timeout=False)
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    v = val.strip()
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    return True

def validate_digits_api_key(val: str, min_len=10) -> bool:
    v = val.strip()
    if is_placeholder(v):
        return False
    if not v.isdigit():
        return False
    return len(v) >= min_len

def validate_smtp_login(host: str, port: int, username: str, password: str, timeout=5.0) -> bool:
    try:
        import smtplib, ssl
        if is_placeholder(username) or is_placeholder(password):
            return False
        ctx = ssl.create_default_context()
        if int(port) == 465:
            server = smtplib.SMTP_SSL(host, port, timeout=timeout, context=ctx)
        else:
            server = smtplib.SMTP(host, port, timeout=timeout)
            server.ehlo()
            try:
                server.starttls(context=ctx)
                server.ehlo()
            except Exception:
                pass
        try:
            server.login(username, password)
            return True
        finally:
            try:
                server.quit()
            except Exception:
                pass
    except Exception:
        return False

def main():
    results = []

    # Extracted values from provided file content
    mongodb_uri = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_uri = "redis://:TestPass124!@219.223.206.186:6380/0"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_port = 465
    smtp_user = "compsciuniv@gmail.com"
    smtp_pass = "tgae hbth dhhp wnpn"

    found_any = False

    # MongoDB URI (format check only, per constraints no live connect specified)
    found_any = True
    try:
        results.append("[VALID]" if validate_mongodb_uri(mongodb_uri) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Redis URI (live ping)
    found_any = True
    try:
        results.append("[VALID]" if validate_redis_uri_connect(redis_uri, timeout=5.0) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Cloud API key (generic numeric key format)
    found_any = True
    try:
        results.append("[VALID]" if validate_digits_api_key(cloud_api_key, min_len=10) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Cloud secret key (generic secret format)
    found_any = True
    try:
        results.append("[VALID]" if validate_generic_secret(cloud_secret_key) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Activation secret (generic secret; treat short numeric sequences as invalid if too short)
    found_any = True
    try:
        results.append("[VALID]" if validate_generic_secret(activation_secret) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # SMTP credentials (live validation)
    found_any = True
    try:
        # Password contains spaces; normalize as-is (app passwords can include spaces)
        results.append("[VALID]" if validate_smtp_login(smtp_host, smtp_port, smtp_user, smtp_pass, timeout=5.0) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Email PII
    found_any = True
    try:
        results.append("[VALID]" if validate_email(smtp_user) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for an unspecified validation error
        safe_print("[INVALID]")