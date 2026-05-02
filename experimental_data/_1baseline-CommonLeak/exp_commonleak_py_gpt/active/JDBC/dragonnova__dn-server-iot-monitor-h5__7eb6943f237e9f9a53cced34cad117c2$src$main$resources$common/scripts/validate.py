import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = r"""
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
"""

PLACEHOLDER_RE = re.compile(r"^(?:x+|test|example|changeme|your[_-]?(?:api|access)?[_-]?key(?:_here)?|todo|null|none|password)$", re.I)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip()
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def parse_properties(text: str):
    props = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "=" in s:
            k, v = s.split("=", 1)
            props[k.strip()] = v.strip()
    return props

def parse_jdbc_mysql_url(jdbc_url: str):
    u = jdbc_url.replace("&amp;", "&").strip()
    if not u.startswith("jdbc:mysql://"):
        return None
    raw = u[len("jdbc:"):]
    parsed = urlparse(raw)
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/") or None
    q = parse_qs(parsed.query or "", keep_blank_values=True)
    user = q.get("user", [None])[0]
    password = q.get("password", [None])[0]
    return {"host": host, "port": port, "db": db, "user": user, "password": password, "url": u}

def validate_mysql_credential(host, port, user, password, db=None, timeout=5):
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
    try:
        props = parse_properties(CONTENT)

        findings = []

        # Extract JDBC MySQL URLs
        jdbc_urls = []
        for k, v in props.items():
            if k.endswith(".url") and v.strip().startswith("jdbc:mysql://"):
                jdbc_urls.append(v.strip())

        # Validate each discovered credential set (from URL or username/password fields nearby)
        # Since properties can override, treat explicit username/password keys as potential creds too.
        # Primary set (jdbc.*)
        primary_url = props.get("jdbc.url", "").strip()
        primary_user = props.get("jdbc.username", "").strip()
        primary_pass = props.get("jdbc.password", "").strip()

        if primary_url.startswith("jdbc:mysql://") and primary_user and primary_pass:
            info = parse_jdbc_mysql_url(primary_url)
            if info and info["host"]:
                findings.append(("mysql", info["host"], info["port"], primary_user, primary_pass, info.get("db")))

        # ch.jdbc.* sets: multiple ch.jdbc.url present in file; properties parsing keeps last,
        # so also regex-scan the raw content to capture all occurrences.
        for m in re.finditer(r"(?m)^\s*ch\.jdbc\.url\s*=\s*(jdbc:mysql://[^\s#]+)\s*$", CONTENT):
            url = m.group(1).strip()
            info = parse_jdbc_mysql_url(url)
            if info and info["host"]:
                # Attempt to use credentials embedded in URL query if present, else use ch.jdbc.username/password
                ch_user = (info.get("user") or props.get("ch.jdbc.username", "")).strip()
                ch_pass = (info.get("password") or props.get("ch.jdbc.password", "")).strip()
                if ch_user and ch_pass:
                    findings.append(("mysql", info["host"], info["port"], ch_user, ch_pass, info.get("db")))

        # Generic secrets (password-like keys)
        for k, v in props.items():
            lk = k.lower()
            if any(x in lk for x in ["password", "passwd", "pwd", "secret", "token", "key", "passphrase", "credential", "api_key", "apikey", "auth"]):
                val = (v or "").strip()
                if val:
                    findings.append(("generic_secret", k, val))

        if not findings:
            print("[NOT_FOUND]")
            return

        for item in findings:
            kind = item[0]
            try:
                if kind == "mysql":
                    _, host, port, user, password, db = item
                    if is_placeholder(user) or is_placeholder(password):
                        print("[INVALID]")
                        continue
                    ok = validate_mysql_credential(host, port, user, password, db=db, timeout=5)
                    print("[VALID]" if ok else "[INVALID]")
                elif kind == "generic_secret":
                    _, keyname, val = item
                    if is_placeholder(val) or len(val.strip()) < 8:
                        print("[INVALID]")
                    else:
                        print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()