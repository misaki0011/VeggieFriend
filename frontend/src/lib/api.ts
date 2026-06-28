const BASE = "http://localhost:8000";

export interface FriendshipInfo {
  level: number;
  name: string;
  total_xp: number;
  xp_to_next: number;
  exposure_task: string;
  quiz_enabled: boolean;
}

export interface StateResponse {
  child_name: string;
  child_age: number;
  character_name: string;
  character_image: string;
  friendship: FriendshipInfo;
  vegetables_tried: string[];
}

export interface ChatResponse {
  character_says: string;
  choices: string[];
  is_quiz: boolean;
  correct_answer: string | null;
}

export interface XPResponse extends StateResponse {
  level_up: boolean;
  new_task: string | null;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

export const api = {
  getState: () => request<StateResponse>("/api/state"),

  chat: (selected_choice?: string) =>
    request<ChatResponse>("/api/chat", {
      method: "POST",
      body: JSON.stringify({ selected_choice: selected_choice ?? null }),
    }),

  giveXP: (amount: number, veggie_name?: string) =>
    request<XPResponse>("/api/xp", {
      method: "POST",
      body: JSON.stringify({ amount, veggie_name: veggie_name || null }),
    }),

  removeVeggie: (name: string) =>
    request<{ ok: boolean }>(`/api/veggie/${encodeURIComponent(name)}`, { method: "DELETE" }),

  regeneratePool: () =>
    request<{ queued: number; vegetables: string[] }>("/api/generate-pool/current", { method: "POST" }),

  reset: () => request("/api/reset", { method: "POST" }),
};
