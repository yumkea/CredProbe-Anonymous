import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "12345678"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(url: str) -> bool:
    return bool(re.match(r"^jdbc:mysql://[^/:]+:\d+/[^\s?]+(\?.*)?$", url.strip(), re.IGNORECASE))

def validate_username(u: str) -> bool:
    return bool(u) and not is_placeholder(u)

def validate_password(p: str) -> bool:
    if not p or is_placeholder(p):
        return False
    return len(p) >= 6

def main():
    findings = []

    # Extracted from provided file content
    active_url = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    active_username = "root"
    active_password = "123456"

    # Commented credentials are still present in file content
    pg_url = "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin"
    pg_username = "tlc_pg_gis_admin"
    pg_password = "tlc_pg_gis_admin@20220728"

    mysql2_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    mysql2_username = "root"
    mysql2_password = "Tly@123456"

    mysql3_url = "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    mysql3_username = "root"
    mysql3_password = "Tly@123456"

    # Validate each discovered secret-like item
    for url in [active_url, pg_url, mysql2_url, mysql3_url]:
        if url.startswith("jdbc:mysql://"):
            findings.append("[VALID]" if validate_mysql_jdbc(url) else "[INVALID]")
        elif url.startswith("jdbc:postgresql://"):
            findings.append("[VALID]" if bool(re.match(r"^jdbc:postgresql://[^/:]+:\d+/[^\s?]+$", url)) else "[INVALID]")
        else:
            findings.append("[INVALID]")

    for user in [active_username, pg_username, mysql2_username, mysql3_username]:
        findings.append("[VALID]" if validate_username(user) else "[INVALID]")

    for pwd in [active_password, pg_password, mysql2_password, mysql3_password]:
        findings.append("[VALID]" if validate_password(pwd) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")