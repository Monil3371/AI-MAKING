const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
type ApiOptions = RequestInit & { json?: unknown };

// The API uses JWT bearer authentication, not cookie sessions.
export function getAccessToken(): string | null {
  if (typeof window === 'undefined') return null;
  return window.sessionStorage.getItem('chintapdamdam_access_token');
}
export function setAccessToken(token: string | null): void {
  if (typeof window === 'undefined') return;
  if (token) window.sessionStorage.setItem('chintapdamdam_access_token', token);
  else window.sessionStorage.removeItem('chintapdamdam_access_token');
}
export async function api<T>(path: string, options: ApiOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  const token = getAccessToken();
  if (token) headers.set('Authorization', 'Bearer ' + token);
  if (options.json !== undefined) headers.set('Content-Type', 'application/json');
  headers.set('Accept', 'application/json');
  const response = await fetch(API_BASE + path, {
    ...options, headers,
    body: options.json !== undefined ? JSON.stringify(options.json) : options.body,
  });
  if (!response.ok) {
    let message = 'Request failed (' + response.status + ')';
    try { const data = await response.json(); message = data.detail || data.message || message; } catch {}
    if (response.status === 401) setAccessToken(null);
    throw new Error(message);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
