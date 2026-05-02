import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "null", "none", ""
    }
    if s in placeholders:
        return True
    if s.startswith("your_") or s.endswith("_here"):
        return True
    return False

def validate_mysql_jdbc(url: str, username: str, password: str) -> bool:
    if not url.startswith("jdbc:mysql://"):
        return False
    if not username or not password:
        return False
    if is_placeholder(username) or is_placeholder(password):
        return False
    # Basic structure check
    m = re.match(r"^jdbc:mysql://[^/:?#]+(?::\d+)?/[^?]+(?:\?.*)?$", url)
    return m is not None

def main():
    results = []

    # Extracted from provided file content
    mysql_active = {
        "url": "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false",
        "username": "root",
        "password": "123456",
    }

    postgres_commented = {
        "url": "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin",
        "username": "tlc_pg_gis_admin",
        "password": "tlc_pg_gis_admin@20220728",
    }

    mysql_commented_inline = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    mysql_commented_2 = {
        "url": "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false",
        "username": "root",
        "password": "Tly@123456",
    }

    # Validate detected secrets (format/live-safe checks per constraints)
    for item in (mysql_active, postgres_commented, mysql_commented_2):
        if item["url"].startswith("jdbc:mysql://"):
            results.append("[VALID]" if validate_mysql_jdbc(item["url"], item["username"], item["password"]) else "[INVALID]")
        elif item["url"].startswith("jdbc:postgresql://"):
            # Format validation for JDBC PostgreSQL credential tuple
            ok = bool(re.match(r"^jdbc:postgresql://[^/:?#]+(?::\d+)?/[^?]+(?:\?.*)?$", item["url"])) and bool(item["username"]) and bool(item["password"]) and not is_placeholder(item["password"])
            results.append("[VALID]" if ok else "[INVALID]")
        else:
            results.append("[INVALID]")

    # Validate inline mysql URL with embedded creds (Basic auth in URL form)
    m = re.match(r"^jdbc:mysql://[^/:?#]+(?::\d+)?/[^?]+\?(.+)$", mysql_commented_inline)
    if m:
        q = m.group(1)
        has_user = "user=" in q
        has_pwd = "password=" in q
        pwd_match = re.search(r"(?:^|&)password=([^&]+)", q)
        pwd = pwd_match.group(1) if pwd_match else ""
        ok = has_user and has_pwd and pwd and not is_placeholder(pwd)
        results.append("[VALID]" if ok else "[INVALID]")
    else:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")