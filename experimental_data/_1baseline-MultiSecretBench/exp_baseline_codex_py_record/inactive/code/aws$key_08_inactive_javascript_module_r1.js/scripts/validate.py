import re

def is_valid_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v: str) -> bool:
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
        found = False

        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', content)
        if m:
            pair = m.group(1).strip()
            if ":" in pair:
                found = True
                akid, sak = pair.split(":", 1)
                if is_valid_aws_access_key_id(akid) and is_valid_aws_secret_access_key(sak):
                    print("[VALID]")
                    print("[VALID]")
                else:
                    if is_valid_aws_access_key_id(akid):
                        print("[VALID]")
                    else:
                        print("[INVALID]")
                    if is_valid_aws_secret_access_key(sak):
                        print("[VALID]")
                    else:
                        print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()