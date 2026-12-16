import type { AnalyzeResponse } from './types'

export async function analyzeRequest(
  subject: string,
  message: string,
): Promise<AnalyzeResponse> {
  let response: Response
  try {
    response = await fetch('/api/v1/requests/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ subject: subject || null, message }),
    })
  } catch {
    throw new Error('Der Server ist nicht erreichbar. Läuft das Backend?')
  }

  if (response.status === 422) {
    throw new Error(
      'Die Eingabe ist ungültig. Die Nachricht braucht 10 bis 12000 Zeichen, der Betreff höchstens 300.',
    )
  }
  if (response.status >= 500) {
    throw new Error(
      'Der Server oder der KI-Dienst ist gerade nicht erreichbar. Bitte später erneut versuchen.',
    )
  }
  if (!response.ok) {
    throw new Error(`Die Analyse ist fehlgeschlagen (HTTP ${response.status}).`)
  }

  return response.json()
}