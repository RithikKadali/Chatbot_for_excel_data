export interface ChatRequest {
  chat_id?: string;
  message: string;
}

export interface ChatResponse {
  chat_id: string;
  reply: string;
}

const API_BASE = "/api";

export async function sendMessage(req: ChatRequest): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Chat API ${res.status}: ${text}`);
  }
  return res.json();
}

export async function clearChat(chatId: string): Promise<void> {
  await fetch(`${API_BASE}/chat/${chatId}`, { method: "DELETE" });
}
