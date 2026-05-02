const secretType = "MySQL JDBC URL";
const secretStatus = "inactive";
const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!";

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
