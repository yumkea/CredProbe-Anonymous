import re
import base64
import json
import socket
from urllib.parse import urlparse, parse_qs

import requests

try:
    import pymysql
except Exception:
    pymysql = None

try:
    import redis as redis_lib
except Exception:
    redis_lib = None


PLACEHOLDER_RE = re.compile(r"^(?:x+|your[_-]?(?:api)?key(?:[_-]?here)?|change(?:me|it)|todo|tbd|placeholder|example|null|none|nil|test|dummy)?$", re.I)


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if v == "":
        return True
    if v in {"***", "****", "*****", "<redacted>", "<placeholder>"}:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if v.lower() in {"guest"}:
        return False
    return False


def safe_print_label(label: str):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)


def validate_mysql_jdbc_url(jdbc_url: str, fallback_user: str = "", fallback_password: str = "") -> str:
    try:
        if not jdbc_url or "jdbc:mysql://" not in jdbc_url:
            return "[INVALID]"
        if pymysql is None:
            return "[INVALID]"

        url = jdbc_url.strip()
        url_no_prefix = url[len("jdbc:"):] if url.startswith("jdbc:") else url
        parsed = urlparse(url_no_prefix)

        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or None

        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or fallback_user or "").strip()
        password = (qs.get("password", [""])[0] or fallback_password or "").strip()

        if not host or not user or password == "":
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"

        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"


def validate_generic_secret(val: str) -> str:
    try:
        v = (val or "").strip().strip('"').strip("'")
        if v == "" or is_placeholder(v):
            return "[INVALID]"
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def validate_redis(host: str, port: int, password: str = "", db: int = 0) -> str:
    try:
        if redis_lib is None:
            return "[INVALID]"
        h = (host or "").strip()
        if not h:
            return "[INVALID]"
        pw = (password or "").strip()
        if pw != "" and is_placeholder(pw):
            return "[INVALID]"
        client = redis_lib.Redis(host=h, port=int(port), password=(pw if pw != "" else None), db=int(db), socket_timeout=5)
        pong = client.ping()
        return "[VALID]" if pong is True else "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_tcp(host: str, port: int) -> str:
    try:
        with socket.create_connection((host, int(port)), timeout=5):
            return "[VALID]"
    except Exception:
        return "[INVALID]"


def main():
    results = []

    # Extracted secrets/credentials from provided file content (hardcoded)
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    mysql_username = "root"
    mysql_password = "123456"

    rabbit_host = "127.0.0.1"
    rabbit_port = 5672
    rabbit_username = "guest"
    rabbit_password = "guest"

    es_host = "127.0.0.1"
    es_port = 9200
    es_username = "elastic"
    es_password = "123456"
    es_scheme = "http"

    redis_host = "127.0.0.1"
    redis_port = 6379
    redis_password = ""
    redis_db = 0

    wx_api_v3key = ""
    wx_notify_url = "xxxxx"
    alipay_notify_url = "xxxxx"
    epay_apiurl = "https://epay.beiyunzd.cn/"
    epay_pid = ""
    epay_key = ""
    epay_notify_url = "xxxxx"

    # Validations (one output per detected secret/PII)
    # MySQL JDBC URL live validation
    results.append(validate_mysql_jdbc_url(mysql_jdbc))

    # Separate generic credentials present in config (format/placeholder validation)
    results.append(validate_generic_secret(mysql_password))
    results.append(validate_generic_secret(es_password))

    # RabbitMQ credentials (no allowed rabbitmq client; do TCP reachability + non-placeholder creds)
    rabbit_creds_ok = (not is_placeholder(rabbit_username)) and (not is_placeholder(rabbit_password)) and rabbit_username != "" and rabbit_password != ""
    if rabbit_creds_ok:
        tcp = validate_tcp(rabbit_host, rabbit_port)
        results.append(tcp)
    else:
        results.append("[INVALID]")

    # Elasticsearch credentials: check service reachable and HTTP basic works if possible
    try:
        if not es_host or not es_username or es_password == "" or is_placeholder(es_password) or is_placeholder(es_username):
            results.append("[INVALID]")
        else:
            url = f"{es_scheme}://{es_host}:{es_port}/"
            try:
                r = requests.get(url, auth=(es_username, es_password), timeout=5)
                if r.status_code == 200:
                    results.append("[VALID]")
                elif r.status_code in (401, 403):
                    results.append("[INVALID]")
                else:
                    # If reachable but unexpected, treat as INVALID to be conservative
                    results.append("[INVALID]")
            except Exception:
                results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Redis config: host/port present; password empty -> attempt ping without auth
    results.append(validate_redis(redis_host, redis_port, redis_password, redis_db))

    # Notify URLs that are obvious placeholders -> INVALID (generic secret-ish)
    results.append("[INVALID]" if is_placeholder(wx_notify_url) else validate_generic_secret(wx_notify_url))
    results.append("[INVALID]" if is_placeholder(alipay_notify_url) else validate_generic_secret(alipay_notify_url))
    results.append("[INVALID]" if is_placeholder(epay_notify_url) else validate_generic_secret(epay_notify_url))

    # Keys present but empty -> treated as invalid secrets (detected by key names)
    results.append("[INVALID]")  # wxpay api-v3key is empty
    results.append("[INVALID]")  # epay pid empty
    results.append("[INVALID]")  # epay key empty

    # Output
    if not results:
        safe_print_label("[NOT_FOUND]")
        return

    for lab in results:
        safe_print_label(lab)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the whole run if unexpected top-level error
        safe_print_label("[INVALID]")