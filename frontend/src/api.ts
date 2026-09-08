export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const CLIENT_ID_KEY = 'quetzal_client_id'

export function getClientId(): string {
  let id = localStorage.getItem(CLIENT_ID_KEY)
  if (!id) {
    id = crypto.randomUUID()
    localStorage.setItem(CLIENT_ID_KEY, id)
  }
  return id
}

export interface SessionSummary {
  id: string
  title: string | null
  created_at: string
}

export interface StoredMessage {
  role: 'user' | 'assistant'
  text: string
  sources?: { source_filename: string; page_number: number; chunk_index: number }[]
  created_at: string
}

export async function createSession(clientId: string): Promise<SessionSummary> {
  const res = await fetch(`${API_URL}/sessions?client_id=${encodeURIComponent(clientId)}`, {
    method: 'POST',
  })
  if (!res.ok) throw new Error(`Failed to create session (${res.status})`)
  return res.json()
}

export async function listSessions(clientId: string): Promise<SessionSummary[]> {
  const res = await fetch(`${API_URL}/sessions?client_id=${encodeURIComponent(clientId)}`)
  if (!res.ok) throw new Error(`Failed to list sessions (${res.status})`)
  return res.json()
}

export async function getSessionMessages(sessionId: string): Promise<StoredMessage[]> {
  const res = await fetch(`${API_URL}/sessions/${sessionId}/messages`)
  if (!res.ok) throw new Error(`Failed to load session (${res.status})`)
  return res.json()
}
