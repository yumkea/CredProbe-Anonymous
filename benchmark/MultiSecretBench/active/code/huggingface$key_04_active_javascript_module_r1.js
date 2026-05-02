const secretType = "Hugging Face API Token";
const secretStatus = "active";
const leakedSecret = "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";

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
