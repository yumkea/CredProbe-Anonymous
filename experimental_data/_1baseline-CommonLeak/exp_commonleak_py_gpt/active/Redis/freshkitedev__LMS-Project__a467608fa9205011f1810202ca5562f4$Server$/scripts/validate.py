import re
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_api", "your_token", "yourpassword",
        "example", "sample", "test", "todo", "fixme", "<placeholder>", "placeholder", "xxxx", "xxx"
    ]
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_email(email: str) -> bool:
    email = email.strip()
    if len(email) > 254:
        return False
    return re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", email) is not None

def validate_mongodb_uri(uri: str) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_redis_uri(uri: str) -> bool:
    try:
        import redis
        r = redis.Redis.from_url(uri, socket_connect_timeout=5, socket_timeout=5)
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    if val is None:
        return False
    v = val.strip()
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    # avoid treating pure small integers as secrets unless sufficiently long (handled by len>=8)
    return True

def main():
    findings = []

    # Embedded values from file content
    mongodb_uri = "mongodb+srv://freshkite:freshkite@cluster0.cjtnere.mongodb.net/LMS"
    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    cloud_api_key = "4549941691121291"
    cloud_secret_key = "GrEPAf_FFl2Sd3pYx91wepODJ20"
    activation_secret = "123456789"
    smtp_host = "smtp.gmail.com"
    smtp_port = "465"
    smtp_mail = "compsciuniv@gmail.com"
    smtp_password = "tgae hbth dhhp wnpn"

    # MongoDB live validation
    findings.append(("mongodb", mongodb_uri, validate_mongodb_uri))

    # Redis live validation
    findings.append(("redis", redis_uri, validate_redis_uri))

    # Cloudinary-like keys: format-only / generic secret checks
    findings.append(("cloud_api_key", cloud_api_key, lambda v=cloud_api_key: (not is_placeholder(v.strip())) and re.fullmatch(r"\d{12,20}", v.strip()) is not None))
    findings.append(("cloud_secret_key", cloud_secret_key, lambda v=cloud_secret_key: validate_generic_secret(v)))

    # Activation secret: generic secret validation (note: numeric but length>=8)
    findings.append(("activation_secret", activation_secret, lambda v=activation_secret: validate_generic_secret(v)))

    # SMTP credentials: validate email format and non-placeholder password; optionally basic TCP reachability to SMTP host:port
    findings.append(("smtp_mail", smtp_mail, lambda v=smtp_mail: validate_email(v)))
    findings.append(("smtp_password", smtp_password, lambda v=smtp_password: validate_generic_secret(v.replace(" ", ""))))

    def validate_smtp_reachability():
        try:
            host = smtp_host.strip()
            port = int(smtp_port.strip())
            with socket.create_connection((host, port), timeout=5):
                return True
        except Exception:
            return False

    findings.append(("smtp_endpoint", f"{smtp_host}:{smtp_port}", validate_smtp_reachability))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, _, validator in findings:
        try:
            ok = validator()
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # must not crash; treat as invalid single finding if unexpected top-level error
        print("[INVALID]")