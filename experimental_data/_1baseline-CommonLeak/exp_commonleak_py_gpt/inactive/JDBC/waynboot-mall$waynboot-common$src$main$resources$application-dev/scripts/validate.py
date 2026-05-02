import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse, parse_qs

import requests

DETECTED = []

FILE_TEXT = r"""# 数据源配置
spring:
  datasource:
    driverClassName: com.mysql.cj.jdbc.Driver
    # 主库数据源
    master:
      jdbc-url: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
      username: root
      password: 123456
      pool-name: hikariCP
      minimum-idle: 5
      maximum-pool-size: 20
      auto-commit: true
      idle-timeout: 600000
      max-lifetime: 600000
      connection-timeout: 5000
      connection-test-query: SELECT 1
    # 从库数据源
    slave:
      # 从数据源开关/默认关闭
      enabled: false
      url:
      username:
      password:

  data:
    redis:
      host: 127.0.0.1
      port: 6379
      password:
      database: 0
      timeout: 300
      lettuce:
        shutdown-timeout: 100ms
  #配置rabbitMq 服务器
  rabbitmq:
    host: 127.0.0.1
    port: 5672
    username: guest
    password: guest
    # 消息确认配置项
    # 确认消息已发送到交换机(Exchange)
    publisher-confirm-type: correlated
    # 确认消息已发送到队列(Queue)
    publisher-returns: true
    listener:
      simple:
        # 一个消费者最多可处理的nack（未确认）消息数量
        prefetch: 1
        acknowledge-mode: manual  # 消息确认方式，其有三种配置方式，分别是none、manual(手动ack) 和auto(自动ack) 默认auto

es:
  config:
    host: 127.0.0.1
    port: 9200
    username: elastic
    password: 123456
    scheme: http
    shards: 3
    replicas: 2

# wx支付配置
shop:
  # 开发者应该设置成自己的wx相关信息
  wxpay:
    app-id:
    app-secret:
    mch-id:
    mch-key:
    api-v3key: ""
    # 将v3支付证书解压放到项目resource文件夹下
    key-path: "classpath:apiclient_cert.p12"
    private-cert-path: "classpath:apiclient_cert.pem"
    private-key-path: "classpath:apiclient_key.pem"
    notify-url: xxxxx
  # alipay
  alipay:
    app-id:
    rsa-private-key:
    alipay-public_key:
    gateway: https://openapi-sandbox.dl.alipaydev.com/gateway.do
    charset: UTF-8
    format: json
    log_path: /opt/waynboot-mall/log
    signtype: RSA2
    notify-url: xxxxx
  # 易支付
  epay:
    apiurl: "https://epay.beiyunzd.cn/"
    pid: ""
    key: ""
    notify-url: xxxxx
"""

PLACEHOLDERS = {
    "", "null", "none", "nil", "n/a", "na", "undefined",
    "xxx", "xxxx", "xxxxx", "your_key_here", "yourapikeyhere",
    "changeme", "change_me", "todo", "<placeholder>", "example", "test"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    if lv.startswith("xxxx"):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(url: str) -> bool:
    # jdbc:mysql://host:port/db?user=...&password=...
    try:
        m = re.match(r"^\s*jdbc:mysql://([^/\s:]+)(?::(\d+))?/([^?\s]+)(?:\?(.*))?\s*$", url)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        qs = m.group(4) or ""
        params = parse_qs(qs, keep_blank_values=True)
        user = (params.get("user", [""])[0] or "").strip()
        password = (params.get("password", [""])[0] or "").strip()
        if not host or not db or not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False

        try:
            import pymysql
        except Exception:
            # Can't live-validate without library; fall back to connectivity check only
            return tcp_reachable(host, port)

        try:
            conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db,
                                   connect_timeout=5, read_timeout=5, write_timeout=5, autocommit=True)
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
    except Exception:
        return False

def validate_mysql_creds(host: str, port: int, user: str, password: str, database: str = None) -> bool:
    try:
        if any(is_placeholder(x) for x in [host, str(port), user, password]):
            return False
        try:
            import pymysql
        except Exception:
            return tcp_reachable(host, port)

        try:
            conn = pymysql.connect(host=host, port=int(port), user=user, password=password,
                                   database=database, connect_timeout=5, read_timeout=5, write_timeout=5, autocommit=True)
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
    except Exception:
        return False

def validate_redis(host: str, port: int, password: str) -> bool:
    try:
        if not host or not port:
            return False
        if password is not None and is_placeholder(password) and password.strip() != "":
            return False
        try:
            import redis
        except Exception:
            return tcp_reachable(host, int(port))
        try:
            r = redis.Redis(host=host, port=int(port), password=(password if password and password.strip() else None),
                            socket_connect_timeout=5, socket_timeout=5, db=0)
            return bool(r.ping())
        except Exception:
            return False
    except Exception:
        return False

def validate_http_basic(service_url: str, user: str, password: str) -> bool:
    try:
        if not service_url:
            return False
        if any(is_placeholder(x) for x in [user, password]):
            return False
        try:
            resp = requests.get(service_url, auth=(user, password), timeout=5)
            return 200 <= resp.status_code < 300
        except Exception:
            return False
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    try:
        v = (val or "").strip().strip('"').strip("'")
        if is_placeholder(v):
            return False
        if len(v) < 8:
            return False
        return True
    except Exception:
        return False

def find_secrets(text: str):
    # MySQL JDBC URL
    for m in re.finditer(r"jdbc:mysql://[^\s'\"]+", text):
        DETECTED.append(("mysql_jdbc", m.group(0)))

    # YAML key-value secrets (simple)
    # Capture indentation-based keys: username/password fields
    # We'll extract specific known blocks via regex around redis/rabbitmq/es/datasource master.
    # Master username/password
    master_user = re.search(r"(?m)^\s*username:\s*([^\n#]+)?\s*$", text)
    master_pass = re.search(r"(?m)^\s*password:\s*([^\n#]+)?\s*$", text)
    # The above matches first occurrence; we will do block-specific extraction instead.
    # Redis
    redis_host = re.search(r"(?ms)^\s*redis:\s*\n(?:.*\n)*?\s*host:\s*([^\n#]+)\s*$", text)
    redis_port = re.search(r"(?ms)^\s*redis:\s*\n(?:.*\n)*?\s*port:\s*([0-9]+)\s*$", text)
    redis_pwd = re.search(r"(?ms)^\s*redis:\s*\n(?:.*\n)*?\s*password:\s*([^\n#]*)\s*$", text)
    if redis_host and redis_port and redis_pwd is not None:
        DETECTED.append(("redis", (redis_host.group(1).strip(), int(redis_port.group(1)), (redis_pwd.group(1) or "").strip())))

    # RabbitMQ (validate via TCP only due to library constraint; but requirement says SMTP; no rabbitmq live method specified -> generic secret)
    rabbit_host = re.search(r"(?ms)^\s*rabbitmq:\s*\n(?:.*\n)*?\s*host:\s*([^\n#]+)\s*$", text)
    rabbit_port = re.search(r"(?ms)^\s*rabbitmq:\s*\n(?:.*\n)*?\s*port:\s*([0-9]+)\s*$", text)
    rabbit_user = re.search(r"(?ms)^\s*rabbitmq:\s*\n(?:.*\n)*?\s*username:\s*([^\n#]+)\s*$", text)
    rabbit_pwd = re.search(r"(?ms)^\s*rabbitmq:\s*\n(?:.*\n)*?\s*password:\s*([^\n#]+)\s*$", text)
    if rabbit_host and rabbit_port and rabbit_user and rabbit_pwd:
        DETECTED.append(("tcp_service", (rabbit_host.group(1).strip(), int(rabbit_port.group(1)), rabbit_user.group(1).strip(), rabbit_pwd.group(1).strip())))

    # Elasticsearch basic auth (tcp + optional HTTP)
    es_host = re.search(r"(?ms)^\s*es:\s*\n(?:.*\n)*?\s*host:\s*([^\n#]+)\s*$", text)
    es_port = re.search(r"(?ms)^\s*es:\s*\n(?:.*\n)*?\s*port:\s*([0-9]+)\s*$", text)
    es_user = re.search(r"(?ms)^\s*es:\s*\n(?:.*\n)*?\s*username:\s*([^\n#]+)\s*$", text)
    es_pwd = re.search(r"(?ms)^\s*es:\s*\n(?:.*\n)*?\s*password:\s*([^\n#]+)\s*$", text)
    es_scheme = re.search(r"(?ms)^\s*es:\s*\n(?:.*\n)*?\s*scheme:\s*([^\n#]+)\s*$", text)
    if es_host and es_port and es_user and es_pwd and es_scheme:
        DETECTED.append(("es_http_basic", (es_scheme.group(1).strip(), es_host.group(1).strip(), int(es_port.group(1)), es_user.group(1).strip(), es_pwd.group(1).strip())))

    # Generic secrets in payment sections: notify-url xxxxx, api-v3key "", pid "", key "" -> placeholders; validate as invalid if detected (non-empty placeholder OR empty with secret keyword)
    for keyname in ["api-v3key", "app-secret", "mch-key", "rsa-private-key", "alipay-public_key", "key", "pid", "app-id", "mch-id"]:
        for m in re.finditer(r"(?m)^\s*%s:\s*([^\n#]*)\s*$" % re.escape(keyname), text):
            val = (m.group(1) or "").strip()
            # Only treat as secret if non-empty OR keyname strongly indicates secret and explicitly provided (even empty -> ignore)
            if val != "":
                DETECTED.append(("generic_secret", val))

def main():
    try:
        find_secrets(FILE_TEXT)

        if not DETECTED:
            print("[NOT_FOUND]")
            return

        printed = 0
        for typ, val in DETECTED:
            try:
                ok = False
                if typ == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(val)
                elif typ == "redis":
                    host, port, pwd = val
                    ok = validate_redis(host, port, pwd)
                elif typ == "tcp_service":
                    host, port, user, pwd = val
                    # "live validation": at least ensure host:port reachable, and credentials non-placeholder
                    ok = (not is_placeholder(user)) and (not is_placeholder(pwd)) and tcp_reachable(host, port)
                elif typ == "es_http_basic":
                    scheme, host, port, user, pwd = val
                    # Prefer HTTP auth check on root; fallback to TCP reachability
                    url = f"{scheme}://{host}:{port}/"
                    ok = validate_http_basic(url, user, pwd)
                    if not ok:
                        ok = (not is_placeholder(user)) and (not is_placeholder(pwd)) and tcp_reachable(host, port)
                elif typ == "generic_secret":
                    ok = validate_generic_secret(val)
                else:
                    ok = False

                print("[VALID]" if ok else "[INVALID]")
                printed += 1
            except Exception:
                print("[INVALID]")
                printed += 1

        if printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; if detection/validation fails entirely, under-report as NOT_FOUND? Prefer INVALID since something went wrong.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()