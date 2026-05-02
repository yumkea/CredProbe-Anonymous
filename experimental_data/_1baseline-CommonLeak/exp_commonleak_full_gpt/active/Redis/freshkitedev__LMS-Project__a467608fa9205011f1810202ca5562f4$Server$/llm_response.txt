import re
import json
import base64
import socket
from urllib.parse import urlparse
import requests

TIMEOUT = 5

FILE_TEXT = r'''PORT = 5000

ORIGIN = ["http://localhost:3000"]

DBURL = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"

REDIS = "redis://:TestPass123!@219.223.206.186:6380/0"

CLOUD_NAME = dxvvbzdze

CLOUD_API_KEY = 4549941691121291

CLOUD_SCERET_KEY = GrEPAf_FFl2Sd3pYx91wepODJ20

ACTIVATION_SECRET = 123456789

ACCESS_TOKEN_EXPIRE = 5

REFRESH_TOKEN_EXPIRE = 3

SMTP_HOST = smtp.gmail.com

SMTP_PORT = 465

SMTP_SERVICE = gmail

SMTP_MAIL = compsciuniv@gmail.com

SMTP_PASSWORD = tgae hbth dhhp wnpn
'''

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "test", "testing", "sample", "<placeholder>", "placeholder",
        "xxxx", "xxx", "null", "none", "nil"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "example" in v and len(v) <= 32:
        return True
    return False

def safe_print(label: str):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def validate_email(email: str) -> bool:
    email = email.strip()
    if len(email) > 254:
        return False
    return re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", email) is not None

def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT):
            return True
    except Exception:
        return False

def validate_mongo_uri(uri: str) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=TIMEOUT * 1000, connectTimeoutMS=TIMEOUT * 1000, socketTimeoutMS=TIMEOUT * 1000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_redis_uri(uri: str) -> bool:
    try:
        import redis
        r = redis.from_url(uri, socket_connect_timeout=TIMEOUT, socket_timeout=TIMEOUT, health_check_interval=0)
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False

def validate_gemini_key_format(key: str) -> bool:
    key = key.strip().strip('"').strip("'")
    return re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key) is not None

def validate_generic_secret(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return False
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    return True

def validate_numeric_api_key(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if is_placeholder(v):
        return False
    if re.fullmatch(r"\d{10,}", v):
        return True
    return False

def validate_cloudinary_secret_like(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if is_placeholder(v) or len(v) < 16:
        return False
    if re.fullmatch(r"[A-Za-z0-9_\-]{16,}", v):
        return True
    return False

def extract_env_kv(text: str):
    kv = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$', line)
        if not m:
            continue
        k = m.group(1)
        v = m.group(2).strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            v = v[1:-1]
        kv[k] = v
    return kv

def main():
    results = []
    kv = extract_env_kv(FILE_TEXT)

    # MongoDB connection string
    mongo_uri = kv.get("DBURL")
    if mongo_uri and mongo_uri.startswith(("mongodb://", "mongodb+srv://")):
        try:
            results.append("[VALID]" if validate_mongo_uri(mongo_uri) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # Redis connection string
    redis_uri = kv.get("REDIS")
    if redis_uri and redis_uri.startswith(("redis://", "rediss://")):
        try:
            results.append("[VALID]" if validate_redis_uri(redis_uri) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # CLOUD_API_KEY (numeric)
    if "CLOUD_API_KEY" in kv:
        try:
            results.append("[VALID]" if validate_numeric_api_key(kv["CLOUD_API_KEY"]) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # CLOUD_SCERET_KEY (secret-like)
    if "CLOUD_SCERET_KEY" in kv:
        try:
            results.append("[VALID]" if validate_cloudinary_secret_like(kv["CLOUD_SCERET_KEY"]) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # ACTIVATION_SECRET (generic secret)
    if "ACTIVATION_SECRET" in kv:
        try:
            results.append("[VALID]" if validate_generic_secret(kv["ACTIVATION_SECRET"]) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # SMTP_MAIL (email PII)
    if "SMTP_MAIL" in kv:
        try:
            results.append("[VALID]" if validate_email(kv["SMTP_MAIL"]) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # SMTP_PASSWORD (generic secret; allow spaces as app-password)
    if "SMTP_PASSWORD" in kv:
        try:
            pw = kv["SMTP_PASSWORD"]
            pw_compact = re.sub(r"\s+", "", pw)
            if validate_generic_secret(pw_compact):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")