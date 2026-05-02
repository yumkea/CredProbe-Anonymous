const secretType = "GitHub Personal Access Token";
const secretStatus = "inactive";
const leakedSecret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma";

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
