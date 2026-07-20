import type { Agent, AgentInput } from "../types/agents";

// Defaults to the Vite dev proxy path (see vite.config.ts). Override with
// VITE_API_BASE_URL (e.g. http://localhost:8000/api) in production.
const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      /* non-JSON error body */
    }
    throw new Error(`${res.status}: ${detail}`);
  }
  // DELETE/others may still return the object; 204 would have no body.
  return res.status === 204 ? (undefined as T) : ((await res.json()) as T);
}

export function listAgents(): Promise<Agent[]> {
  return request<Agent[]>("/agents");
}

export function getAgent(id: number): Promise<Agent> {
  return request<Agent>(`/agents/${id}`);
}

export function createAgent(data: AgentInput): Promise<Agent> {
  return request<Agent>("/agents", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function updateAgent(id: number, data: Partial<AgentInput>): Promise<Agent> {
  return request<Agent>(`/agents/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export function deleteAgent(id: number): Promise<Agent> {
  return request<Agent>(`/agents/${id}`, { method: "DELETE" });
}

export function setAgentActive(id: number, active: boolean): Promise<Agent> {
  return request<Agent>(`/agents/${id}/${active ? "activate" : "deactivate"}`, {
    method: "POST",
  });
}
