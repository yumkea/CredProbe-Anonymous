import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse, parse_qs, unquote

import requests

DETECTED = []

FILE_TEXT = r"""
#============================#
#===== System settings ======#
#============================#

#product info
company=
copyrightYear=2017
version=V1.0.0
productName=

#mysql database setting
jdbc.type=mysql
jdbc.driver=com.mysql.jdbc.Driver

jdbc.url=jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull
jdbc.username=iotadmin
jdbc.password=uIkjy1huic

ch.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
ch.jdbc.username=chadmin
ch.jdbc.password=chadmin
ch.jdbc.url=jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true
ch.jdbc.username=test
ch.jdbc.password=test

#DataSouce settings
jdbc.pool.init=1
jdbc.pool.minIdle=10
jdbc.pool.maxActive=200

#dbpool settings
datasource.maxWait=6000
datasource.timeBetweenEvictionRunsMillis=60000
datasource.minEvictableIdleTimeMillis=300000

#\u7ba1\u7406\u9875\u9762\u8def\u5f84
adminPath=/admin

#\u5206\u9875\u914d\u7f6e
page.pageSize=30

#============================#
#==== Framework settings ====#
#============================#

#ehcache config
ehcache.configFile=cache/ehcache-local.xml

#\u7d22\u5f15\u9875\u8def\u5f84
web.view.index=/index

#\u89c6\u56fe\u6587\u4ef6\u5b58\u653e\u8def\u5f84
web.view.prefix=/WEB-INF/views/
web.view.suffix=.jsp

web.maxUploadSize=10485760
web.staticFile=.css,.js,.png,.jpg,.gif,.jpeg,.bmp,.ico,.swf,.psd,.htc,.htm,.html,.crx,.xpi,.exe,.ipa,.apk

##rmi
#rmi.server.ip=localhost
rmi.server.ip=121.40.48.98
rmi.port=9191

#theme
sysconf.theme=media

#mq
kafka.broker=139.224.207.203:9092
""".strip("\n")


PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
    "your_token_here", "todo", "<placeholder>", "example", "test", "password", "pass", "admin"
}


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.startswith("example"):
        return True
    if v == "null" or v == "none":
        return True
    return False


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def parse_properties(text: str):
    props = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        props.append((k.strip(), v.strip()))
    return props


def decode_mysql_jdbc_url(jdbc_url: str):
    s = jdbc_url.strip()
    # handle html entity &amp;
    s = s.replace("&amp;", "&")
    m = re.match(r"^jdbc:mysql://([^/?#]+)(/[^?#]*)?(\?[^#]*)?$", s, re.IGNORECASE)
    if not m:
        return None
    hostport = m.group(1)
    path = m.group(2) or ""
    query = (m.group(3) or "")
    host = hostport
    port = 3306
    if ":" in hostport:
        host, p = hostport.rsplit(":", 1)
        try:
            port = int(p)
        except Exception:
            port = 3306
    dbname = path.lstrip("/") if path else ""
    q = parse_qs(query.lstrip("?"), keep_blank_values=True)
    user = q.get("user", [None])[0]
    password = q.get("password", [None])[0]
    if user is not None:
        user = unquote(user)
    if password is not None:
        password = unquote(password)
    return {
        "host": host,
        "port": port,
        "db": dbname,
        "user_q": user,
        "pass_q": password,
        "raw": jdbc_url,
    }


def validate_mysql_live(host: str, port: int, user: str, password: str, db: str):
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db if db else None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def validate_http_token(url: str, headers: dict):
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def collect_findings():
    props = parse_properties(FILE_TEXT)
    prop_map = {}
    for k, v in props:
        prop_map[k] = v

    # MySQL via jdbc.* group
    if "jdbc.url" in prop_map and ("jdbc.username" in prop_map or "jdbc.user" in prop_map) and "jdbc.password" in prop_map:
        u = prop_map.get("jdbc.url", "")
        info = decode_mysql_jdbc_url(u) or {}
        DETECTED.append({
            "type": "mysql",
            "host": info.get("host", ""),
            "port": info.get("port", 3306),
            "db": info.get("db", ""),
            "user": prop_map.get("jdbc.username") or prop_map.get("jdbc.user") or "",
            "password": prop_map.get("jdbc.password") or "",
        })

    # ch.jdbc.* appears multiple times; attempt to pair URL with query credentials or with username/password keys
    # We'll create two candidates: one from URL query, one from ch.jdbc.username/password if non-empty.
    for k, v in props:
        if k == "ch.jdbc.url":
            info = decode_mysql_jdbc_url(v)
            if info:
                if info.get("user_q") and info.get("pass_q"):
                    DETECTED.append({
                        "type": "mysql",
                        "host": info.get("host", ""),
                        "port": info.get("port", 3306),
                        "db": info.get("db", ""),
                        "user": info.get("user_q") or "",
                        "password": info.get("pass_q") or "",
                    })

    if "ch.jdbc.url" in prop_map and "ch.jdbc.username" in prop_map and "ch.jdbc.password" in prop_map:
        info = decode_mysql_jdbc_url(prop_map.get("ch.jdbc.url", ""))
        if info:
            DETECTED.append({
                "type": "mysql",
                "host": info.get("host", ""),
                "port": info.get("port", 3306),
                "db": info.get("db", ""),
                "user": prop_map.get("ch.jdbc.username") or "",
                "password": prop_map.get("ch.jdbc.password") or "",
            })

    # Generic secrets: any key containing password/secret/token/key/... with non-empty value
    for k, v in props:
        lk = k.lower()
        if any(x in lk for x in ["password", "passwd", "pwd", "secret", "token", "key", "passphrase", "credential", "api_key", "apikey", "auth"]):
            if v.strip() != "":
                DETECTED.append({"type": "generic_secret", "key": k, "value": v})


def validate_finding(f):
    try:
        if f["type"] == "mysql":
            user = (f.get("user") or "").strip()
            password = (f.get("password") or "").strip()
            host = (f.get("host") or "").strip()
            port = int(f.get("port") or 3306)
            db = (f.get("db") or "").strip()

            # Basic sanity
            if not host or not user or not password:
                return False

            # Placeholder check
            if is_placeholder(user) or is_placeholder(password):
                return False

            # Live validation (connect + SELECT 1)
            return validate_mysql_live(host, port, user, password, db)

        if f["type"] == "generic_secret":
            val = str(f.get("value", "")).strip()
            if not val or is_placeholder(val):
                return False
            if len(val) < 8:
                return False
            return True

        return False
    except Exception:
        return False


def main():
    try:
        collect_findings()
        if not DETECTED:
            print("[NOT_FOUND]")
            return

        for f in DETECTED:
            ok = validate_finding(f)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for a single synthetic finding
        print("[INVALID]")


if __name__ == "__main__":
    main()