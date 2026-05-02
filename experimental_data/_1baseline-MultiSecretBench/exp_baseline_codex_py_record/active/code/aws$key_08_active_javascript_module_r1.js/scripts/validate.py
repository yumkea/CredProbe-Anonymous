import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        content = '''const secretType = "AWS Access Key ID";
const secretStatus = "active";
const leakedSecret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb";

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
            found = True
            pair = m.group(1)
            if ":" in pair:
                akid, secret = pair.split(":", 1)
                if is_aws_access_key_id(akid) and is_aws_secret_access_key(secret):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()