import type { CSSProperties } from 'react'
import type { AnalyzeResponse, TriageStatus, Urgency } from '../types'
import { cardStyle } from '../styles'
import DraftEditor from './DraftEditor'

const URGENCY_LABEL: Record<Urgency, string> = {
  low: 'Niedrig',
  normal: 'Normal',
  high: 'Hoch',
}

const URGENCY_STYLE: Record<Urgency, CSSProperties> = {
  low: { background: '#2e7d32', color: '#fff' },
  normal: { background: '#f9a825', color: '#1c1f24' },
  high: { background: '#c62828', color: '#fff' },
}

const TRIAGE_LABEL: Record<TriageStatus, string> = {
  ready_for_processing: 'Bereit zur Bearbeitung',
  clarification_needed: 'Rückfrage nötig',
}

const badgeStyle: CSSProperties = {
  display: 'inline-block',
  padding: '0.15rem 0.6rem',
  borderRadius: 12,
  fontSize: '0.85rem',
  fontWeight: 600,
}

function List({ items }: { items: string[] }) {
  return (
    <ul style={{ margin: '0.25rem 0 0', paddingLeft: '1.25rem' }}>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  )
}

export default function ResultView({ result }: { result: AnalyzeResponse }) {
  const { analysis, triage } = result
  const info = analysis.extracted_information

  const rows: [string, string | null][] = [
    ['Vertragsnummer', info.policy_number],
    ['Gewünschter Beginn', info.requested_start_date],
    ['Produkt oder Policentyp', info.product_or_policy_type],
  ]
  const knownRows = rows.filter((row): row is [string, string] => row[1] !== null)

  return (
    <section>
      <div style={{ ...cardStyle, background: '#fff8e1', borderColor: '#f9a825' }}>
        <strong>Vorschlag, keine Entscheidung.</strong> Die Analyse muss von einer
        berechtigten Person geprüft werden.
      </div>

      <div style={cardStyle}>
        <h2 style={{ marginTop: 0 }}>Einordnung</h2>
        <p>
          <strong>{TRIAGE_LABEL[triage.status]}</strong>{' '}
          <span style={{ ...badgeStyle, ...URGENCY_STYLE[triage.priority] }}>
            Dringlichkeit: {URGENCY_LABEL[triage.priority]}
          </span>
        </p>
        {triage.reasons.length > 0 && (
          <>
            <div>Gründe (Regeln im Code):</div>
            <List items={triage.reasons} />
          </>
        )}
      </div>

      <div style={cardStyle}>
        <h2 style={{ marginTop: 0 }}>Analyse</h2>
        <p><strong>Kategorie:</strong> {analysis.category}</p>
        <p><strong>Anliegen:</strong> {analysis.customer_concern}</p>
        <p><strong>Zusammenfassung:</strong> {analysis.summary}</p>
      </div>

      <div style={cardStyle}>
        <h2 style={{ marginTop: 0 }}>Erkannte Angaben</h2>
        {knownRows.length === 0 && info.other_details.length === 0 ? (
          <p>Keine ausdrücklichen Angaben erkannt.</p>
        ) : (
          <>
            {knownRows.map(([label, value]) => (
              <p key={label} style={{ margin: '0.25rem 0' }}>
                <strong>{label}:</strong> {value}
              </p>
            ))}
            {info.other_details.length > 0 && <List items={info.other_details} />}
          </>
        )}

        <h3>Fehlende Angaben</h3>
        {analysis.missing_information.length === 0 ? (
          <p style={{ margin: 0 }}>Laut Analyse nichts.</p>
        ) : (
          <List items={analysis.missing_information} />
        )}
      </div>

      <div style={cardStyle}>
        <h2 style={{ marginTop: 0 }}>Vorschlag für den nächsten Schritt</h2>

      {result.clarification_draft ? (
        <DraftEditor draft={result.clarification_draft} />
      ) : (
        triage.status === 'clarification_needed' && (
          <div style={cardStyle}>
            Für diesen Fall konnte kein Rückfrage-Entwurf erstellt werden. Die
            Analyse ist trotzdem gültig.
          </div>
        )
      )}

        <p style={{ marginBottom: 0 }}>{analysis.recommended_next_step}</p>
      </div>

      <p style={{ fontSize: '0.85rem', color: '#555' }}>{analysis.limitations_note}</p>
    </section>
  )
}