// Appels vers l'API FastAPI. En Docker, nginx redirige /api vers le proxy blue/green.
const BASE = import.meta.env.VITE_API_URL ?? "/api";

async function request(path, options = {}) {
  const started = performance.now();
  const response = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(body.detail) ? body.detail[0]?.msg : body.detail;
    throw new Error(`${response.status} — ${detail ?? response.statusText}`);
  }
  // latence vue par le navigateur (réseau + modèle), en plus de latency_ms mesurée par l'API
  return { ...body, roundTripMs: Math.round(performance.now() - started) };
}

export const getHealth = () => request("/health");
export const getMetadata = () => request("/model/metadata");
export const visualize = (text) =>
  request("/predict/visualize", { method: "POST", body: JSON.stringify({ text }) });
