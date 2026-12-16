const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
type ApiOptions = RequestInit & { json?: unknown };
export async function api<T>(path: string, options: ApiOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.json !== undefined) headers.set('Content-Type', 'application/json');
  headers.set('Accept', 'application/json');
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers, body: options.json !== undefined ? JSON.stringify(options.json) : options.body, credentials: 'include' });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try { const data = await response.json(); message = data.detail || data.message || message; } catch {}
    throw new Error(message);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
export async function streamChat(message: string, conversationId: string | null, onToken: (token: string) => void, onConversationId?: (id: string) => void) {
  const response = await fetch(`${API_BASE}/api/v1/chat/stream`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' }, body: JSON.stringify({ message, conversation_id: conversationId }) });
  if (!response.ok || !response.body) throw new Error(response.status === 401 ? 'Please sign in again.' : `Chat request failed (${response.status})`);
  const reader = response.body.getReader(); const decoder = new TextDecoder(); let buffer = '';
  while (true) { const { value, done } = await reader.read(); if (done) break; buffer += decoder.decode(value, { stream: true }); const events = buffer.split('\n\n'); buffer = events.pop() || ''; for (const event of events) { const line = event.split('\n').find(x => x.startsWith('data:')); if (!line) continue; const raw = line.slice(5).trim(); if (raw === '[DONE]') return; try { const data = JSON.parse(raw); if (typeof data.conversation_id === 'string') onConversationId?.(data.conversation_id); if (data.token) onToken(data.token); if (data.error) throw new Error(data.error); } catch (error) { if (error instanceof SyntaxError) onToken(raw); else throw error; } } }
}
