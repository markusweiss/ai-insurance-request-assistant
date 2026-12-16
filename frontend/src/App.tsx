import { useState } from 'react'

type HealthResponse = { status: string }

export default function App() {
  const [status, setStatus] = useState<string>('noch nicht geprüft')

  async function checkApi() {
    try {
      const response = await fetch('/health')
      const data: HealthResponse = await response.json()
      setStatus(data.status)
    } catch {
      setStatus('API nicht erreichbar')
    }
  }

  return (
    <main style={{ fontFamily: 'sans-serif', maxWidth: 720, margin: '2rem auto' }}>
      <h1>AI Insurance Request Assistant</h1>
      <button onClick={checkApi}>API prüfen</button>
      <p>Status: {status}</p>
    </main>
  )
}