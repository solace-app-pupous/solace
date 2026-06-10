// ============================================
// 🔐 Privacy Models — Solace Chapter 2.13
// RA 10173 Data Privacy Act Compliance
// ============================================

export interface PrivacyDashboard {
  has_consented: boolean;
  consent_date: string | null;
  data_summary: DataSummary;
}

export interface DataSummary {
  mood_entries: number;
  journal_entries: number;
  selfcare_logs: number;
  breathing_sessions: number;
  consent_records: number;
}

export interface ConsentRecord {
  id: number;
  action: string;
  timestamp: string;
  ip_address?: string;
  details?: string;
}

export interface ConsentUpdatePayload {
  consent_given: boolean;
}

export interface ConsentUpdateResponse {
  message: string;
  consent_given: boolean;
  timestamp: string;
}

export interface ExportDataResponse {
  message: string;
  data: any;
  exported_at: string;
}

export interface DeleteDataResponse {
  message: string;
  deleted_at: string;
}