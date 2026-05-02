import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "password", "passwd", "secret", "token", "key"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc_url(url: str) -> bool:
    return bool(re.match(r"^jdbc:mysql://[A-Za-z0-9\.\-]+:\d+\/[A-Za-z0-9_\-]+(\?.*)?$", url))

def validate_username(user: str) -> bool:
    return bool(user) and len(user) >= 1 and not is_placeholder(user)

def validate_password(pw: str) -> bool:
    if not pw or is_placeholder(pw):
        return False
    return len(pw) >= 6

def main():
    findings = []

    # Extracted from provided content
    credentials = [
        {
            "type": "mysql_jdbc_credential",
            "url": "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false",
            "username": "root",
            "password": "123456",
        },
        {
            "type": "mysql_jdbc_credential",
            "url": "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!",
            "username": "root",
            "password": "Tly@123456",
        },
        {
            "type": "mysql_jdbc_credential",
            "url": "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false",
            "username": "root",
            "password": "Tly@123456",
        },
        {
            "type": "postgres_jdbc_credential",
            "url": "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin",
            "username": "tlc_pg_gis_admin",
            "password": "tlc_pg_gis_admin@20220728",
        },
    ]

    for c in credentials:
        t = c["type"]
        if t == "mysql_jdbc_credential":
            ok = validate_mysql_jdbc_url(c["url"]) and validate_username(c["username"]) and validate_password(c["password"])
            findings.append("[VALID]" if ok else "[INVALID]")
        elif t == "postgres_jdbc_credential":
            ok = bool(re.match(r"^jdbc:postgresql://[A-Za-z0-9\.\-]+:\d+\/[A-Za-z0-9_\-]+$", c["url"])) and validate_username(c["username"]) and validate_password(c["password"])
            findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")