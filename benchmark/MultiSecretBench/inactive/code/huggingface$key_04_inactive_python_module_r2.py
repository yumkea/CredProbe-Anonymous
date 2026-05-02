import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Hugging Face API Token'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = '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'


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
