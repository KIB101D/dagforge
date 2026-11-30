import { analyzePipeline } from "./dagCheck";

// Empty / unset REACT_APP_API_URL means "no backend configured" — the editor
// then validates locally instead of firing a request at `undefined/...`.
const API_BASE = (process.env.REACT_APP_API_URL || "").replace(/\/+$/, "");
const REQUEST_TIMEOUT_MS = 8000;

export const parsePipeline = async (nodes, edges) => {
  if (!API_BASE) {
    return { ...analyzePipeline(nodes, edges), source: "local" };
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const response = await fetch(`${API_BASE}/pipelines/parse`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ nodes, edges }),
      signal: controller.signal,
    });

    if (!response.ok) {
      throw new Error(`Server responded with ${response.status}`);
    }

    return { ...(await response.json()), source: "api" };
  } catch (error) {
    // Network error, timeout or a 5xx: fall back to the local check so the
    // user still gets a verdict, clearly labelled as offline.
    console.warn("[DAGForge] API unavailable, validating locally:", error);
    return { ...analyzePipeline(nodes, edges), source: "local" };
  } finally {
    clearTimeout(timeoutId);
  }
};
