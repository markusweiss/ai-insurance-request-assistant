import type { AnalyzeResponse } from './types'

export async function analyzeRequest(
  subject: string,
  message: string,
): Promise<AnalyzeResponse> {
  const response = await fetch('/api/v1/requests/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ subject: subject || null, message }),
  })

  if (!response.ok) {
    throw new Error(`Die Analyse ist fehlgeschlagen (HTTP ${response.status}).`)
  }

  return response.json()
}