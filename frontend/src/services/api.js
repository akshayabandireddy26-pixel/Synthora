const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const DEVICE_ID_KEY = "synthora-anonymous-device-id";

export function getDeviceId() {
  let id = localStorage.getItem(DEVICE_ID_KEY);
  if (!id) {
    id = globalThis.crypto?.randomUUID?.() ||
      "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, c => {
        const r = Math.random() * 16 | 0;
        return (c === "x" ? r : (r & 3 | 8)).toString(16);
      });
    localStorage.setItem(DEVICE_ID_KEY, id);
  }
  return id;
}

async function historyRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-Device-ID": getDeviceId(),
      ...options.headers,
    },
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "History request failed");
  return data;
}

export async function fetchResearchHistory() {
  const data = await historyRequest("/api/history");
  return data.history || [];
}

export async function saveResearchHistory(result) {
  return historyRequest("/api/history", {
    method: "POST",
    body: JSON.stringify(result),
  });
}

export async function deleteResearchHistory(id) {
  return historyRequest(`/api/history/${encodeURIComponent(id)}`, {
    method: "DELETE",
  });
}

export async function checkBackendHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) throw new Error("Backend health check failed");
  return response.json();
}

export { API_BASE_URL };


export async function createResearchSession() {
  return historyRequest("/api/sessions", { method: "POST" });
}

export async function fetchResearchSessions() {
  const data = await historyRequest("/api/sessions");
  return data.sessions || [];
}
