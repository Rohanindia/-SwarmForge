import type { SwarmState } from "@swarmforge/shared";

export interface StartRunInput {
  goal: string;
  demoMode: boolean;
  scenarioId?: string;
}

export async function startSwarm(input: StartRunInput): Promise<SwarmState> {
  const response = await fetch("/api/swarm/start", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    throw new Error(await response.text());
  }

  return response.json();
}

export async function getSwarm(id: string): Promise<SwarmState> {
  const response = await fetch(`/api/swarm/${id}`);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function retrySwarm(
  id: string,
  reason?: string,
): Promise<SwarmState> {
  const response = await fetch(`/api/swarm/${id}/retry`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ reason }),
  });

  if (!response.ok) {
    throw new Error(await response.text());
  }

  return response.json();
}
