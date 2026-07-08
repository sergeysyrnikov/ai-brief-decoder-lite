export type RiskSeverity = "low" | "medium" | "high";

export interface BriefRisk {
  risk: string;
  severity: RiskSeverity;
  reason: string;
}

export interface BriefDecodeResult {
  summary: string;
  goals: string[];
  deliverables: string[];
  constraints: string[];
  risks: BriefRisk[];
  clarifying_questions: string[];
  recommended_next_action: string;
}

export interface BriefRunError {
  code: string;
  message: string;
}

export interface DecodeBriefResponse {
  run_id: string;
  status: "pending" | "completed" | "failed";
  result?: BriefDecodeResult;
  error?: BriefRunError;
}

export interface BriefRunResponse extends DecodeBriefResponse {
  input_text: string;
  raw_provider_output?: string | null;
  created_at?: string | null;
  updated_at?: string | null;
}
