const secretType = "Redis Connection String";
const secretStatus = "inactive";
const leakedSecret = "redis://:TestPass124!@219.223.206.186:6380/0";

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
