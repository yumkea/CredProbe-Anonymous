import re
import socket

CONTENT = r'''package com.pig.easy.bpm.generator;

import com.baomidou.mybatisplus.annotation.DbType;
import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.generator.AutoGenerator;
import com.baomidou.mybatisplus.generator.InjectionConfig;
import com.baomidou.mybatisplus.generator.config.*;
import com.baomidou.mybatisplus.generator.config.po.TableInfo;
import com.baomidou.mybatisplus.generator.config.rules.NamingStrategy;
import org.apache.commons.lang3.StringUtils;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * todo:
 *
 * @author : pig
 * @date : 2020/5/12 19:49
 */
public class MybaticPlusGenerator {

    /**
     * 数据库地址 记得修改
     */
//    public static String DB_URL = "jdbc:mysql://IP:端口/数据库名称?useUnicode=true&characterEncoding=utf8&zeroDateTimeBehavior=convertToNull";
    public static String DB_URL = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";

    /**
     * 数据库用户
     */
//    public static String USER = "数据库用户名称";
    public static String USER = "testuser";

    /**
     * 数据库密码
     */
   // public static String PASSWORD = "用户卡用户密码";
    public static String PASSWORD = "TestPass123!";

    /**
     * 参与逆向工程的表名
     **/
    public static String[] INCLUDE_TABLE_NAMES = new String[]{"bpm_message_content","bpm_message_white_list"};
    /**
     * 不参与逆向工程的表名
     **/
    public static String[] EXCLUDE_TABLE_NAMES = new String[]{""};
    /**
     * 表id，用哪一种生成策略，如下面用的是分布式全局唯一ID，是不是分布式暂时没考就哈
     */
    public static IdType TABLE_ID_TYPE = IdType.AUTO;
    /**
     * 是否去掉生成实体的属性名前缀,如表有t_table1,m_table2，则这个值可以为 = new String[]{"t","m"}
     */

    public static String[] FIELD_PREFIX = new String[]{"bpm"};
    private static String BASE_MODULE_NAME = "bpm";
    public static final String TABLE_PREFIX = "bpm_";

    public static final String SUPER_SERVICE_CLASS = "com.pig.easy.bpm.service.impl.BeseServiceImpl";
    public static final String SUPER_CONTROLLER_CLASS = "com.pig.easy.bpm.controller.BaseController";
    /**
     * 项目存储位置
     */
    public static String PROJECT_GENERATE_DISK = System.getProperty("user.dir") + "/src/main/java";
    public static String WEB_PROJECT_GENERATE_DISK = System.getProperty("user.dir") + "/easy-"+ BASE_MODULE_NAME + "-web";
    public static String PROVIDER_PROJECT_GENERATE_DISK = System.getProperty("user.dir") + "/easy-"+ BASE_MODULE_NAME + "-provider";
    public static String INTERFACE_PROJECT_GENERATE_DISK = System.getProperty("user.dir") + "/easy-"+ BASE_MODULE_NAME + "-interface";
    public static String PARENT_PACKAGE = "com/pig/easy/"+ BASE_MODULE_NAME;
    public static String PARENT_PACKAGE_TEMP = "com.pig.easy." + BASE_MODULE_NAME;

    public static String DTO_RESPONSE = PARENT_PACKAGE_TEMP + ".dto.response";
    public static String DTO_REQUEST = PARENT_PACKAGE_TEMP + ".dto.request";
    public static String VO_REQUEST = PARENT_PACKAGE_TEMP + ".vo.request";
    /**
     * 数据库驱动名
     */
    public static String DRIVER_CLASS_NAME = "com.mysql.cj.jdbc.Driver";
    /**
     * 数据库类型
     */
    public static String DB_TYPE = DbType.MYSQL.name();


    /**
     * 创建人
     */
    public static String AUTHOR = "pig";
    /**
     * 表字段生成对应的实体类时，字段属性是否需要强制带上注解
     */
    public static boolean ENABLE_TABLE_FIELD_ANNOTATION = false;
}
'''

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(url: str) -> bool:
    m = re.search(r'jdbc:mysql://([^/:?#]+)(?::(\d{1,5}))?/([^?;#]+)', url, re.IGNORECASE)
    if not m:
        return False
    host = m.group(1).strip()
    port = int(m.group(2) or "3306")
    if port < 1 or port > 65535:
        return False
    return tcp_check(host, port, timeout=5.0)

def is_non_placeholder_secret(val: str) -> bool:
    v = (val or "").strip()
    if len(v) < 8:
        return False
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your_key", "yourtoken", "your_token",
        "todo", "example", "test", "password", "<placeholder>", "xxx", "xxxxx", "fillme", "replace"
    ]
    if any(p in low for p in placeholders):
        return False
    return True

def main():
    results = []

    db_url_match = re.search(r'public\s+static\s+String\s+DB_URL\s*=\s*"([^"]+)"\s*;', CONTENT)
    user_match = re.search(r'public\s+static\s+String\s+USER\s*=\s*"([^"]+)"\s*;', CONTENT)
    pass_match = re.search(r'public\s+static\s+String\s+PASSWORD\s*=\s*"([^"]+)"\s*;', CONTENT)

    db_url = db_url_match.group(1) if db_url_match else None
    user = user_match.group(1) if user_match else None
    password = pass_match.group(1) if pass_match else None

    found_any = False

    if db_url and "jdbc:mysql://" in db_url.lower():
        found_any = True
        try:
            ok = validate_mysql_jdbc_url(db_url)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if user is not None:
        if user.strip() != "" and user.strip().lower() not in ("root", "user", "username", "admin", "test", "guest"):
            found_any = True
            try:
                results.append("[VALID]" if len(user.strip()) >= 3 else "[INVALID]")
            except Exception:
                results.append("[INVALID]")

    if password is not None:
        if password.strip() != "":
            found_any = True
            try:
                results.append("[VALID]" if is_non_placeholder_secret(password) else "[INVALID]")
            except Exception:
                results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")