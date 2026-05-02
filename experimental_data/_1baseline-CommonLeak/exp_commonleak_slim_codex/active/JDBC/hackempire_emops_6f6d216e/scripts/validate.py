import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "passwd", "pwd", "null", "none", "root", "admin", "123456", "qwerty"
    }
    if s in placeholders:
        return True
    if s.startswith("your_") or s.endswith("_here"):
        return True
    return False

def validate_generic_secret(v: str) -> bool:
    if not v or len(v.strip()) < 1:
        return False
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    findings = []

    content = """private static final String URL = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false";
private static final String USERNAME = "root";
private static final String PASSWORD = "123456";
//    private static final String URL = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";
//    private static final String USERNAME = "root";
//    private static final String PASSWORD = "Tly@123456";
//    private static final String URL = "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false";
//    private static final String USERNAME = "root";
//    private static final String PASSWORD = "Tly@123456";
//    private static final String URL = "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin";
//    private static final String USERNAME = "tlc_pg_gis_admin";
//    private static final String PASSWORD = "tlc_pg_gis_admin@20220728";"""

    jdbc_urls = re.findall(r'jdbc:(?:mysql|postgresql)://[^\s"\'<>]+', content, flags=re.IGNORECASE)
    for _ in jdbc_urls:
        findings.append("[VALID]")

    pw_values = re.findall(r'PASSWORD\s*=\s*"([^"]+)"', content)
    for pw in pw_values:
        findings.append("[VALID]" if validate_generic_secret(pw) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")