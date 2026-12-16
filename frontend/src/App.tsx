import { useState } from 'react'
import { analyzeRequest } from './api'
import type { AnalyzeResponse } from './types'

export default function App() {
  const [subject, setSubject] = useState('')
  const [message, setMessage] = useState('')
  const [result, setResult] = useState<AnalyzeResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // The API requires at least 10 characters in the message.
  const canSubmit = message.trim().length >= 10 && !loading

  async function handleSubmit() {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await analyzeRequest(subject.trim(), message.trim()))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unbekannter Fehler.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main style={{ fontFamily: 'sans-serif', maxWidth: 720, margin: '2rem auto', padding: '0 1rem' }}>
      <h1>AI Insurance Request Assistant</h1>
      <p>Prototyp, bitte nur synthetische Beispieldaten eingeben.</p>

      <label>
        Betreff (optional)
        <input
          value={subject}
          onChange={(event) => setSubject(event.target.value)}
          style={{ display: 'block', width: '100%', marginBottom: '1rem' }}
        />
      </label>

      <label>
        Nachricht des Kunden
        <textarea
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          rows={6}
          style={{ display: 'block', width: '100%', marginBottom: '1rem' }}
        />
      </label>

      <button onClick={handleSubmit} disabled={!canSubmit}>
        {loading ? 'Analysiere ...' : 'Anfrage analysieren'}
      </button>

      {error && <p style={{ color: '#b00020' }}>{error}</p>}

      {result && (
        <pre style={{ background: '#fff', padding: '1rem', overflow: 'auto' }}>
          {JSON.stringify(result, null, 2)}
        </pre>
      )}
    </main>
  )
}