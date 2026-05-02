import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MongoDB Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'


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
