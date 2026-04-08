import { LeakReport, OpponentProfile, TableStrategy } from "./types";

function getApiBase(): string {
  if (process.env.NEXT_PUBLIC_API_BASE) {
    return process.env.NEXT_PUBLIC_API_BASE;
  }

  if (typeof window !== "undefined") {
    return `${window.location.protocol}//${window.location.hostname}:8000`;
  }

  return "http://127.0.0.1:8000";
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${getApiBase()}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function fetchPlayers(): Promise<{ players: string[] }> {
  return request("/api/players");
}

export function fetchProfile(player: string): Promise<OpponentProfile> {
  return request(`/api/opponents/${encodeURIComponent(player)}`);
}

export function fetchLeaks(player: string): Promise<LeakReport> {
  return request(`/api/players/${encodeURIComponent(player)}/leaks`);
}

export function fetchTableStrategy(players: string[]): Promise<TableStrategy> {
  return request("/api/table-strategy", {
    method: "POST",
    body: JSON.stringify({ players })
  });
}
