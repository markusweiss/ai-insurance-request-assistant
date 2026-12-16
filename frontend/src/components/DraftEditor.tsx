import { useState } from 'react'
import type { ClarificationDraft } from '../types'
import { cardStyle } from '../styles'

type CopyState = 'idle' | 'subject' | 'body' | 'error'

export default function DraftEditor({ draft }: { draft: ClarificationDraft }) {
  const [subject, setSubject] = useState(draft.subject)
  const [body, setBody] = useState(draft.body)
  const [copied, setCopied] = useState<CopyState>('idle')

  async function copy(text: string, which: 'subject' | 'body') {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(which)
    } catch {
      setCopied('error')
    }
  }

  const messages: Record<CopyState, string> = {
    idle: '',
    subject: 'Betreff kopiert.',
    body: 'Text kopiert.',
    error: 'Kopieren nicht möglich. Bitte den Text markieren und manuell kopieren.',
  }

  return (
    <div style={cardStyle}>
      <h2 style={{ marginTop: 0 }}>Entwurf für eine Rückfrage</h2>
      <p style={{ marginTop: 0 }}>
        {draft.draft_note} Es wird nichts automatisch versendet.
      </p>

      <label>
        Betreff
        <input
          value={subject}
          onChange={(event) => setSubject(event.target.value)}
          style={{ display: 'block', width: '100%', marginBottom: '0.5rem' }}
        />
      </label>
      <button onClick={() => copy(subject, 'subject')}>Betreff kopieren</button>

      <label style={{ display: 'block', marginTop: '1rem' }}>
        Text
        <textarea
          value={body}
          onChange={(event) => setBody(event.target.value)}
          rows={10}
          style={{ display: 'block', width: '100%', marginBottom: '0.5rem' }}
        />
      </label>
      <button onClick={() => copy(body, 'body')}>Text kopieren</button>

      <p role="status" style={{ minHeight: '1.5rem' }}>
        {messages[copied]}
      </p>
    </div>
  )
}