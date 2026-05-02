import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
