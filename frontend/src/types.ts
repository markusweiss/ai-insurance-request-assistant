export type Urgency = 'low' | 'normal' | 'high'
export type TriageStatus = 'ready_for_processing' | 'clarification_needed'

export interface ExtractedInformation {
  policy_number: string | null
  requested_start_date: string | null
  product_or_policy_type: string | null
  other_details: string[]
}

export interface RequestAnalysis {
  category: string
  customer_concern: string
  urgency: Urgency
  extracted_information: ExtractedInformation
  missing_information: string[]
  summary: string
  recommended_next_step: string
  requires_human_review: boolean
  limitations_note: string
}

export interface TriageResult {
  status: TriageStatus
  priority: Urgency
  reasons: string[]
}

export interface ClarificationDraft {
  subject: string
  body: string
  draft_note: string
}

export interface AnalyzeResponse {
  analysis: RequestAnalysis
  triage: TriageResult
  clarification_draft: ClarificationDraft | null
}