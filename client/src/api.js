const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export function saveTokens(tokens) {
  localStorage.setItem("shipboard-access", tokens.access);
  localStorage.setItem("shipboard-refresh", tokens.refresh);
}

export function clearTokens() {
  localStorage.removeItem("shipboard-access");
  localStorage.removeItem("shipboard-refresh");
}

async function request(path, options = {}, retry = true) {
  const headers = new Headers(options.headers || {});
  const access = localStorage.getItem("shipboard-access");
  if (access) headers.set("Authorization", `Bearer ${access}`);
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (response.status === 401 && retry) {
    const refresh = localStorage.getItem("shipboard-refresh");
    if (refresh) {
      const refreshed = await fetch(`${API_URL}/auth/refresh/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh }),
      });
      if (refreshed.ok) {
        const tokens = await refreshed.json();
        saveTokens({ access: tokens.access, refresh });
        return request(path, options, false);
      }
    }
    clearTokens();
    window.dispatchEvent(new Event("shipboard:logout"));
  }
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    const message =
      typeof payload === "object"
        ? Object.entries(payload)
            .map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(", ") : value}`)
            .join(" · ")
        : String(payload);
    throw new ApiError(message || `Request failed (${response.status})`, response.status);
  }
  if (response.status === 204) return null;
  return response.json();
}

const json = (method, body) => ({ method, body: JSON.stringify(body) });

export const api = {
  register: (body) => request("/auth/register/", json("POST", body)),
  login: (body) => request("/auth/login/", json("POST", body)),
  currentUser: () => request("/auth/me/"),
  projects: () => request("/projects/"),
  createProject: (body) => request("/projects/", json("POST", body)),
  members: (projectId) => request(`/projects/${projectId}/members/`),
  addMember: (projectId, body) => request(`/projects/${projectId}/members/`, json("POST", body)),
  analytics: (projectId) => request(`/projects/${projectId}/analytics/`),
  tickets: (query) => request(`/tickets/?${query}`),
  createTicket: (body) => request("/tickets/", json("POST", body)),
  updateTicket: (ticketId, body) => request(`/tickets/${ticketId}/`, json("PATCH", body)),
  deleteTicket: (ticketId) => request(`/tickets/${ticketId}/`, { method: "DELETE" }),
  comments: (ticketId) => request(`/comments/?ticket=${ticketId}`),
  addComment: (ticketId, body) =>
    request("/comments/", json("POST", { ticket: ticketId, body })),
  activity: (ticketId) => request(`/activity/?ticket=${ticketId}`),
  projectActivity: (projectId) => request(`/activity/?project=${projectId}`),
};
