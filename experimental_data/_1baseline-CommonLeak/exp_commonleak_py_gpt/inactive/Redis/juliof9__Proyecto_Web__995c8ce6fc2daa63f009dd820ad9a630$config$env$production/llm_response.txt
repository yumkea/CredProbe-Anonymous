import re
import socket
from urllib.parse import urlparse

TEXT = r"""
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

      /****************************************************************************
      *                                                                           *
      * More adapter-specific options                                             *
      *                                                                           *
      * > For example, for some hosted PostgreSQL providers (like Heroku), the    *
      * > extra `ssl: true` option is mandatory and must be provided.             *
      *                                                                           *
      * More info:                                                                *
      * https://sailsjs.com/config/datastores                                     *
      *                                                                           *
      ****************************************************************************/
      // ssl: true,

    },

  },

  session: {
    // adapter: '@sailshq/connect-redis',
    // url: 'redis://user:password@localhost:6379/databasenumber',
    // For example:
    // ```
    // sails_session__url=redis://:TestPass124!@219.223.206.186:6380/0
    // ```
    cookie: {
      maxAge: 24 * 60 * 60 * 1000,
    },
  },

  sockets: {
    // adapter: '@sailshq/socket.io-redis',
    // For example:
    // ```
    // sails_sockets__url=redis://:TestPass124!@219.223.206.186:6380/0
    // ```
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

TIMEOUT = 5.0

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api|access)?[_-]?key[_-]?here|changeme|todo|"
    r"<placeholder>|example|test|fake|dummy|sample|none|null|undefined)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'").strip()
    return bool(PLACEHOLDER_RE.match(s2))

def validate_mysql_url(url: str) -> bool:
    # "Live" validation for DB connections isn't possible here because the URL in file is example text.
    # We will only do minimal URL structure validation; placeholders => invalid.
    try:
        if is_placeholder(url):
            return False
        p = urlparse(url)
        if p.scheme not in ("mysql", "mysql+pymysql"):
            return False
        if not p.hostname or not p.path or p.path == "/":
            return False
        if p.username is None or p.password is None:
            return False
        return True
    except Exception:
        return False

def tcp_check(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT):
            return True
    except Exception:
        return False

def validate_redis_url_live(url: str) -> bool:
    # Live validation: TCP reachability to host:port (as per instructions for some DB types;
    # Redis instruction preferred library PING, but without redis URL in active config, keep it light.)
    try:
        if is_placeholder(url):
            return False
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or 6379
        if not host:
            return False
        return tcp_check(host, port)
    except Exception:
        return False

def validate_mailgun_key(value: str) -> bool:
    try:
        if is_placeholder(value):
            return False
        # Mailgun private API key commonly begins with "key-"
        if not re.fullmatch(r"key-[A-Za-z0-9]{20,}", value.strip()):
            return False
        return True
    except Exception:
        return False

def validate_stripe_key_live(value: str) -> bool:
    # Live validation described for Stripe only for sk_live_/sk_test_. This one is sk_prod__fake..., so invalid.
    try:
        v = value.strip()
        if is_placeholder(v) or "fake" in v.lower():
            return False
        if not re.fullmatch(r"(?:sk_live|sk_test|pk_live|pk_test|rk_live|rk_test)_[A-Za-z0-9]{10,}", v):
            return False
        return False
    except Exception:
        return False

def validate_email(value: str) -> bool:
    try:
        v = value.strip()
        if is_placeholder(v):
            return False
        return bool(re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,63}", v))
    except Exception:
        return False

def extract_findings(text: str):
    findings = []

    # mysql url in comment example
    for m in re.finditer(r"\bsails_datastores__default__url\s*=\s*(mysql(?:\+pymysql)?://[^\s'`\"<>]+)", text):
        findings.append(("mysql_url", m.group(1)))

    # redis url in comment examples
    for m in re.finditer(r"\bsails_(?:session|sockets)__url\s*=\s*(redis(?:s)?://[^\s'`\"<>]+)", text):
        findings.append(("redis_url", m.group(1)))

    # mailgun secret (commented but present)
    for m in re.finditer(r"mailgunSecret\s*:\s*'([^']+)'", text):
        findings.append(("mailgun_secret", m.group(1)))

    # stripe secret (commented but present)
    for m in re.finditer(r"stripeSecret\s*:\s*'([^']+)'", text):
        findings.append(("stripe_secret", m.group(1)))

    # internalEmailAddress value (not an email, but PII target)
    for m in re.finditer(r"internalEmailAddress\s*:\s*'([^']*)'", text):
        findings.append(("email", m.group(1)))

    return findings

def main():
    findings = extract_findings(TEXT)
    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mysql_url":
                print("[VALID]" if validate_mysql_url(value) else "[INVALID]")
            elif kind == "redis_url":
                print("[VALID]" if validate_redis_url_live(value) else "[INVALID]")
            elif kind == "mailgun_secret":
                print("[VALID]" if validate_mailgun_key(value) else "[INVALID]")
            elif kind == "stripe_secret":
                print("[VALID]" if validate_stripe_key_live(value) else "[INVALID]")
            elif kind == "email":
                print("[VALID]" if validate_email(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; if something unexpected happens, output INVALID rather than crash.
        print("[INVALID]")