const secretType = "Database Connection String";
const secretStatus = "active";
const leakedSecret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb";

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
