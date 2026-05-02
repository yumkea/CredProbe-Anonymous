import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "passwd", "pwd", "root", "admin", "123456", "qwerty", "letmein"
    }
    if s in placeholders:
        return True
    if re.fullmatch(r"(.)\1{5,}", s):
        return True
    return False

def validate_mysql_jdbc(url: str, username: str, password: str) -> bool:
    if not url.startswith("jdbc:mysql://"):
        return False
    if "://" not in url or "?" not in url:
        return False
    if not username or not password:
        return False
    if is_placeholder(password):
        return False
    return True

def main():
    findings = []

    # Active credentials in file
    url_active = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    user_active = "root"
    pass_active = "123456"
    findings.append(validate_mysql_jdbc(url_active, user_active, pass_active))

    # Commented credentials still present in file content (treat as found secrets)
    url_pg = "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin"
    user_pg = "tlc_pg_gis_admin"
    pass_pg = "tlc_pg_gis_admin@20220728"
    findings.append(bool(url_pg.startswith("jdbc:postgresql://") and user_pg and pass_pg and not is_placeholder(pass_pg)))

    url_mysql2 = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    user_mysql2 = "root"
    pass_mysql2 = "Tly@123456"
    findings.append(validate_mysql_jdbc(url_mysql2, user_mysql2, pass_mysql2))

    url_mysql3 = "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    user_mysql3 = "root"
    pass_mysql3 = "Tly@123456"
    findings.append(validate_mysql_jdbc(url_mysql3, user_mysql3, pass_mysql3))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")