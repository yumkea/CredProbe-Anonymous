import re
import socket
from urllib.parse import urlparse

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

#ch.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
#ch.jdbc.username=chadmin
#ch.jdbc.password=chadmin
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


PLACEHOLDER_RE = re.compile(
    r"^(?:x{2,}|placeholder|your[_-]?(?:api)?key[_-]?here|change(?:me)?|todo|example|test|null|none|password|secret)$",
    re.IGNORECASE,
)

def is_placeholder(v: str) -> bool:
    v2 = v.strip().strip('"').strip("'")
    if not v2:
        return True
    return bool(PLACEHOLDER_RE.match(v2))

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def parse_mysql_jdbc_url(jdbc_url: str):
    u = jdbc_url.strip()
    if not u.lower().startswith("jdbc:mysql://"):
        return None
    rest = u[len("jdbc:"):]
    parsed = urlparse(rest)
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/") or None
    return host, port, db

def validate_mysql_connection(jdbc_url: str, user: str, password: str) -> bool:
    try:
        import pymysql
    except Exception:
        return False
    parsed = parse_mysql_jdbc_url(jdbc_url)
    if not parsed:
        return False
    host, port, db = parsed
    if not host:
        return False
    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            ssl=None,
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

def find_properties(content: str):
    props = {}
    for line in content.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("!"):
            continue
        if "=" in s:
            k, v = s.split("=", 1)
            props[k.strip()] = v.strip()
    return props

def main():
    results = []
    try:
        props = find_properties(CONTENT)

        # Primary JDBC MySQL credentials
        if "jdbc.url" in props and "jdbc.username" in props and "jdbc.password" in props:
            url = props["jdbc.url"]
            user = props["jdbc.username"]
            pwd = props["jdbc.password"]
            if is_placeholder(pwd) or is_placeholder(user):
                results.append(False)
            else:
                ok = validate_mysql_connection(url, user, pwd)
                results.append(ok)

        # Secondary JDBC MySQL credentials (appear to be placeholders)
        if "ch.jdbc.url" in props and "ch.jdbc.username" in props and "ch.jdbc.password" in props:
            url = props["ch.jdbc.url"].replace("&amp;", "&")
            user = props["ch.jdbc.username"]
            pwd = props["ch.jdbc.password"]
            if is_placeholder(pwd) or is_placeholder(user):
                results.append(False)
            else:
                ok = validate_mysql_connection(url, user, pwd)
                results.append(ok)

        # Host:port endpoints (PII/secrets none; but treat as generic reachability validations for config creds are not requested)
        # Not outputting for these to avoid over-reporting.

        if not results:
            print("[NOT_FOUND]")
            return

        for ok in results:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for detected items, else NOT_FOUND
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()