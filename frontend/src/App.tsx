import { useEffect, useRef, useState } from 'react'
import './App.css'
import { AnswerText } from './AnswerText'
import {
  API_URL,
  getClientId,
  createSession,
  listSessions,
  getSessionMessages,
  type SessionSummary,
} from './api'

interface Source {
  source_filename: string
  page_number: number
  chunk_index: number
}

interface Message {
  role: 'user' | 'assistant'
  text: string
  sources?: Source[]
}

interface UploadedDoc {
  filename: string
  chunks: number
}

function App() {
  const clientId = useRef(getClientId())
  const [sessions, setSessions] = useState<SessionSummary[]>([])
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [question, setQuestion] = useState('')
  const [asking, setAsking] = useState(false)
  const [docs, setDocs] = useState<UploadedDoc[]>([])
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    initSessions()
  }, [])

  async function initSessions() {
    try {
      const existing = await listSessions(clientId.current)
      if (existing.length > 0) {
        setSessions(existing)
        await selectSession(existing[0].id)
      } else {
        await startNewChat()
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load sessions')
    }
  }

  async function startNewChat() {
    try {
      const session = await createSession(clientId.current)
      setSessions((prev) => [session, ...prev])
      setActiveSessionId(session.id)
      setMessages([])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start a new chat')
    }
  }

  async function selectSession(sessionId: string) {
    setActiveSessionId(sessionId)
    try {
      const history = await getSessionMessages(sessionId)
      setMessages(history.map((m) => ({ role: m.role, text: m.text, sources: m.sources })))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load session')
    }
  }

  async function handleUpload(file: File) {
    setUploading(true)
    setError(null)
    try {
      const formData = new FormData()
      formData.append('file', file)

      const res = await fetch(`${API_URL}/documents`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) throw new Error(`Upload failed (${res.status})`)

      const data = await res.json()
      setDocs((prev) => [...prev, { filename: data.filename, chunks: data.chunks_stored }])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  async function handleAsk(e: React.FormEvent) {
    e.preventDefault()
    const trimmed = question.trim()
    if (!trimmed || asking || !activeSessionId) return

    setMessages((prev) => [...prev, { role: 'user', text: trimmed }])
    setQuestion('')
    setAsking(true)
    setError(null)

    try {
      const url = `${API_URL}/query?question=${encodeURIComponent(trimmed)}&session_id=${activeSessionId}`
      const res = await fetch(url, { method: 'POST' })
      if (!res.ok) throw new Error(`Query failed (${res.status})`)

      const data = await res.json()
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: data.answer, sources: data.sources },
      ])
      setSessions((prev) =>
        prev.map((s) => (s.id === activeSessionId && !s.title ? { ...s, title: trimmed } : s)),
      )
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Query failed')
      setMessages((prev) => prev.slice(0, -1))
    } finally {
      setAsking(false)
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <button className="new-chat-button" onClick={startNewChat}>
          + New chat
        </button>
        <div className="session-list">
          {sessions.map((s) => (
            <button
              key={s.id}
              className={`session-item ${s.id === activeSessionId ? 'session-item-active' : ''}`}
              onClick={() => selectSession(s.id)}
            >
              {s.title || 'New chat'}
            </button>
          ))}
        </div>
      </aside>

      <div className="main">
        <header className="header">
          <div className="header-title">
            <img src="/queztal-logo.png" alt="Quetzal" className="logo" />
            <div>
              <h1>Quetzal</h1>
              <p>Ask questions about your documents</p>
            </div>
          </div>

          <div className="upload-area">
            <label className="upload-button">
              <svg viewBox="0 0 20 20" fill="none" className="upload-icon">
                <path
                  d="M10 3v9m0-9 3.5 3.5M10 3 6.5 6.5M4 14v1a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2v-1"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              {uploading ? 'Uploading…' : 'Upload PDF'}
              <input
                ref={fileInputRef}
                type="file"
                accept="application/pdf"
                hidden
                disabled={uploading}
                onChange={(e) => {
                  const file = e.target.files?.[0]
                  if (file) handleUpload(file)
                }}
              />
            </label>
            {docs.length > 0 && (
              <ul className="doc-list">
                {docs.map((d, i) => (
                  <li key={i}>
                    {d.filename} <span className="doc-meta">{d.chunks} chunks</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </header>

        {error && <div className="error-banner">{error}</div>}

        <div className="chat-column">
          <section className="chat">
            {messages.length === 0 && (
              <div className="empty-state">
                <img src="/queztal-logo.png" alt="" className="empty-state-logo" />
                <h2>Ready when you are</h2>
                <p>Upload a PDF, then ask a question about it.</p>
              </div>
            )}
            {messages.map((m, i) => (
              <div key={i} className={`message-row message-row-${m.role}`}>
                <div className="avatar">{m.role === 'user' ? 'You' : 'AI'}</div>
                <div className={`message message-${m.role}`}>
                  {m.role === 'assistant' ? (
                    <AnswerText text={m.text} />
                  ) : (
                    <div className="message-text">{m.text}</div>
                  )}
                  {m.sources && m.sources.length > 0 && (
                    <div className="sources">
                      {m.sources.map((s, j) => (
                        <span key={j} className="source-chip">
                          {s.source_filename} · p.{s.page_number}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {asking && (
              <div className="message-row message-row-assistant">
                <div className="avatar">AI</div>
                <div className="message message-assistant message-pending">Thinking…</div>
              </div>
            )}
          </section>

          <form className="composer" onSubmit={handleAsk}>
            <input
              type="text"
              placeholder="Ask a question about your doc…"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              disabled={asking}
            />
            <button type="submit" disabled={asking || !question.trim()}>
              Ask
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}

export default App
