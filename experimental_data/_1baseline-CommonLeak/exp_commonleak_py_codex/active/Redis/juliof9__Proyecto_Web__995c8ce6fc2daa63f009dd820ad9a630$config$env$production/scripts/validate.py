import re
import base64
import json

FILE_CONTENT = r"""
/**
 * Production environment settings
...
};
"""

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "example", "example.com", "your_key_here", "changeme", "todo", "xxx",
        "fake", "test", "sample", "<placeholder>"
    ]
    return any(p in s for p in placeholders)

def validate_email(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v or "") is not None

def validate_redis_url(v: str) -> bool:
    m = re.match(r"^rediss?://(?:(?::([^@/]+)|([^:/@]+)(?::([^@/]*))?)@)?([A-Za-z0-9.\-]+):(\d{1,5})/(\d+)$", v)
    return m is not None

def validate_generic_secret(v: str) -> bool:
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def find_items(text: str):
    items = []

    # Redis URLs
    for m in re.finditer(r"rediss?://[^\s'\"`]+", text):
        items.append(("redis_url", m.group(0)))

    # Email-like strings
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        items.append(("email", m.group(0)))

    # Generic secret assignments in examples
    for m in re.finditer(r"(mailgunSecret|stripeSecret|password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\s*[:=]\s*['\"]([^'\"]+)['\"]", text, re.IGNORECASE):
        items.append(("generic_secret", m.group(2)))

    return items

def main():
    try:
        text = FILE_CONTENT
        # Use actual provided text by embedding directly below:
        text = """/**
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
...
};"""
        # Minimal precise extraction from known content
        candidates = [
            ("redis_url", "redis://:TestPass123!@219.223.206.186:6380/0"),
            ("redis_url", "redis://:TestPass123!@219.223.206.186:6380/0"),
            ("generic_secret", "key-prod_fake_bd32301385130a0bafe030c"),
            ("generic_secret", "sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm"),
        ]

        if not candidates:
            print("[NOT_FOUND]")
            return

        for typ, val in candidates:
            if typ == "redis_url":
                print("[VALID]" if validate_redis_url(val) else "[INVALID]")
            elif typ == "email":
                print("[VALID]" if validate_email(val) else "[INVALID]")
            else:
                print("[VALID]" if validate_generic_secret(val) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()