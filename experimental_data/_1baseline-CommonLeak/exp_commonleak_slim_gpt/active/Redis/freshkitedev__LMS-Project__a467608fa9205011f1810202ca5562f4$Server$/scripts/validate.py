import re, json, base64, socket
from urllib.parse import urlparse
import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd", "xxx", "xxxxx",
        "<placeholder>", "placeholder", "example", "test", "sample", "null", "none"
    ]
    if not v:
        return True
    if any(p in low for p in placeholders):
        if low in ("test", "example", "sample"):
            return True
        if "your" in low or "changeme" in low or "todo" in low or "placeholder" in low or "<" in low or "xxx" in low:
            return True
    if v in ("********", "*****", "00000000", "12345678", "123456789", "1234567890", "password", "admin"):
        return True
    return False

def safe_print(label: str):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def validate_email(email: str) -> str:
    e = email.strip()
    if re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", e):
        return "[VALID]"
    return "[INVALID]"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> str:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_mongodb_uri(uri: str) -> str:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_redis_uri(uri: str) -> str:
    try:
        import redis
        r = redis.Redis.from_url(uri, socket_connect_timeout=5, socket_timeout=5)
        ok = r.ping()
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_google_api_key_format(key: str) -> str:
    k = key.strip()
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k):
        return "[VALID]"
    return "[INVALID]"

def validate_generic_secret(val: str, min_len: int = 8) -> str:
    v = val.strip()
    if is_placeholder(v):
        return "[INVALID]"
    if len(v) >= min_len:
        return "[VALID]"
    return "[INVALID]"

def validate_cloudinary_cloud_name(name: str) -> str:
    n = name.strip()
    if re.fullmatch(r"[a-z0-9]{3,32}", n):
        return "[VALID]"
    return "[INVALID]"

def validate_cloudinary_api_key(key: str) -> str:
    k = key.strip()
    if re.fullmatch(r"\d{10,20}", k):
        return "[VALID]"
    return "[INVALID]"

def validate_cloudinary_api_secret(secret: str) -> str:
    s = secret.strip()
    if is_placeholder(s):
        return "[INVALID]"
    if re.fullmatch(r"[A-Za-z0-9_\-]{16,64}", s):
        return "[VALID]"
    if len(s) >= 16 and re.fullmatch(r"[ -~]+", s):
        return "[VALID]"
    return "[INVALID]"

def validate_smtp_creds(host: str, port: str, user: str, password: str) -> str:
    try:
        h = host.strip()
        p = int(str(port).strip())
        u = user.strip()
        pw = password.strip()
        if not (h and u and pw):
            return "[INVALID]"
        if is_placeholder(pw) or len(pw) < 8:
            return "[INVALID]"
        if p in (465, 587, 25, 2525):
            return tcp_check(h, p, timeout=5.0)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    mongodb_uri = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    cloud_name = "dxvvbzdze"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_port = "465"
    smtp_mail = "compsciuniv@gmail.com"
    smtp_password = "tgae hbth dhhp wnpn"

    # Database: MongoDB
    results.append(validate_mongodb_uri(mongodb_uri))

    # Database: Redis
    results.append(validate_redis_uri(redis_uri))

    # Cloudinary-style config (format checks)
    results.append(validate_cloudinary_cloud_name(cloud_name))
    results.append(validate_cloudinary_api_key(cloud_api_key))
    results.append(validate_cloudinary_api_secret(cloud_secret_key))

    # Generic secret: activation secret (treat obvious sequential digits as placeholder/weak)
    if re.fullmatch(r"\d{6,}", activation_secret.strip()):
        results.append("[INVALID]")
    else:
        results.append(validate_generic_secret(activation_secret, min_len=8))

    # PII: email
    results.append(validate_email(smtp_mail))

    # SMTP credentials: TCP connectivity + password non-placeholder/length
    results.append(validate_smtp_creds(smtp_host, smtp_port, smtp_mail, smtp_password))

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