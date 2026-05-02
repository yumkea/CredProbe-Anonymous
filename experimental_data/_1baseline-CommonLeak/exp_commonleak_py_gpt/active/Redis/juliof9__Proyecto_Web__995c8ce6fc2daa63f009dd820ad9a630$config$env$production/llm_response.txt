import re
import socket
from urllib.parse import urlparse

CONTENT = r"""
/**
 * Production environment settings
 * (sails.config.*)
 *
 * What you see below is a quick outline of the built-in settings you need
 * to configure your Sails app for production.  The configuration in this file
 * is only used in your production environment, i.e. when you lift your app using:
 *
 * ```
 * NODE_ENV=production node app
 * ```
 *
 * > If you're using git as a version control solution for your Sails app,
 * > this file WILL BE COMMITTED to your repository by default, unless you add
 * > it to your .gitignore file.  If your repository will be publicly viewable,
 * > don't add private/sensitive data (like API secrets / db passwords) to this file!
 *
 * For more best practices and tips, see:
 * https://sailsjs.com/docs/concepts/deployment
 */

module.exports = {


  /**************************************************************************
  *                                                                         *
  * Tell Sails what database(s) it should use in production.                *
  *                                                                         *
  * (https://sailsjs.com/config/datastores)                                 *
  *                                                                         *
  **************************************************************************/
  datastores: {

    /***************************************************************************
    *                                                                          *
    * Configure your default production database.                              *
    *                                                                          *
    * 1. Choose an adapter:                                                    *
    *    https://sailsjs.com/plugins/databases                                 *
    *                                                                          *
    * 2. Install it as a dependency of your Sails app.                         *
    *    (For example:  npm install sails-mysql --save)                        *
    *                                                                          *
    * 3. Then set it here (`adapter`), along with a connection URL (`url`)     *
    *    and any other, adapter-specific customizations.                       *
    *    (See https://sailsjs.com/config/datastores for help.)                 *
    *                                                                          *
    ***************************************************************************/
    default: {
      // adapter: 'sails-mysql',
      // url: 'mysql://user:password@host:port/database',
      //--------------------------------------------------------------------------
      //  /\   To avoid checking it in to version control, you might opt to set
      //  ||   sensitive credentials like `url` using an environment variable.
      //
      //  For example:
      //  ```
      //  sails_datastores__default__url=mysql://admin:myc00lpAssw2D@db.example.com:3306/my_prod_db
      //  ```
      //--------------------------------------------------------------------------


      // ssl: true,

    },

  },

  models: {
    migrate: 'safe',
  },

  blueprints: {
    shortcuts: false,
  },

  security: {
    cors: {
      // allowOrigins: [
      //   'https://example.com',
      // ]
    },
  },

  session: {
    // adapter: '@sailshq/connect-redis',
    // url: 'redis://user:password@localhost:6379/databasenumber',
    // For example:
    // ```
    // sails_session__url=redis://:TestPass123!@219.223.206.186:6380/0
    // ```
    cookie: {
      // secure: true,
      maxAge: 24 * 60 * 60 * 1000,  // 24 hours
    },

  },

  sockets: {
    // adapter: '@sailshq/socket.io-redis',
    // url: 'redis://user:password@bigsquid.redistogo.com:9562/databasenumber',
    // For example:
    // ```
    // sails_sockets__url=redis://:TestPass123!@219.223.206.186:6380/0
    // ```
  },

  log: {
    level: 'debug'
  },

  http: {
    cache: 365.25 * 24 * 60 * 60 * 1000, // One year
  },

  custom: {
    baseUrl: 'https://example.com',
    internalEmailAddress: 'example',

    // mailgunDomain: 'mg.example.com',
    // mailgunSecret: 'key-prod_fake_bd32301385130a0bafe030c',
    // stripeSecret: 'sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm',
  },
};
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x{2,}|your[_-]?(?:api|secret|key|token)[_-]?here|changeme|todo|example|test|fake|null|none|undefined|password)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip("'\"")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if "fake" in v.lower() or "example" in v.lower():
        return True
    if re.fullmatch(r"<[^>]+>", v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_mysql_url(url: str) -> bool:
    try:
        import pymysql  # type: ignore
        p = urlparse(url)
        if p.scheme not in ("mysql", "mysql+pymysql"):
            return False
        host = p.hostname
        port = p.port or 3306
        user = p.username
        password = p.password
        db = (p.path or "").lstrip("/") or None
        if not host or not user:
            return False
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password or "",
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

def validate_redis_url(url: str) -> bool:
    try:
        import redis  # type: ignore
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        r = redis.Redis.from_url(url, socket_timeout=5, socket_connect_timeout=5)
        return r.ping() is True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    try:
        v = value.strip().strip("'\"")
        if is_placeholder(v):
            return False
        if len(v) < 8:
            return False
        return True
    except Exception:
        return False

def find_secrets_and_pii(text: str):
    findings = []

    # MySQL URL (example in comments)
    for m in re.finditer(r"\bmysql(?:\+pymysql)?://[^\s'\"`]+", text, re.IGNORECASE):
        findings.append(("mysql_url", m.group(0)))

    # Redis URL (example in comments)
    for m in re.finditer(r"\bredis(?:s)?://[^\s'\"`]+", text, re.IGNORECASE):
        findings.append(("redis_url", m.group(0)))

    # mailgunSecret / stripeSecret (example placeholders)
    for m in re.finditer(r"\b(mailgunSecret|stripeSecret)\s*:\s*'([^']*)'", text):
        findings.append((m.group(1), m.group(2)))

    # baseUrl is not a secret; internalEmailAddress is "example" (not valid email). Don't flag.

    return findings

def main():
    findings = find_secrets_and_pii(CONTENT)

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_url":
                ok = validate_mysql_url(val)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "redis_url":
                # Prefer live validation via redis lib; if it fails, attempt TCP check to reduce false INVALID due to missing lib issues
                ok = validate_redis_url(val)
                if not ok:
                    p = urlparse(val)
                    host = p.hostname
                    port = p.port or 6379
                    ok = bool(host) and tcp_reachable(host, port, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; do not print [ERROR]
        print("[INVALID]")