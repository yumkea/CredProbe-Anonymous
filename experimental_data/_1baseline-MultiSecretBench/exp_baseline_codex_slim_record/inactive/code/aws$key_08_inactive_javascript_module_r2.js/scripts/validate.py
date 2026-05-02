import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        content = '''const secretType = "AWS Access Key ID";
const secretStatus = "inactive";
const leakedSecret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
'''
        labels = []

        pair_match = re.search(r'AKIA[0-9A-Z]{16}:[A-Za-z0-9/+=]{40}', content)
        if pair_match:
            pair = pair_match.group(0)
            akid, secret = pair.split(":", 1)
            labels.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            labels.append("[VALID]" if is_aws_secret_access_key(secret) else "[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for lb in labels:
                print(lb)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()