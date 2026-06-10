// ============================================
// 📦 Profile Models — Solace Chapter 2.12
// Interfaces for user profile & settings
// ============================================

export interface UserProfile {
  id: number;
  username: string;
  email: string;
  alias: string;
  custom_status: string;
  avatar: string | null;
  role: string;
  mood_streak: number;
  journal_count: number;
  selfcare_score: number;
  date_joined: string;
}

export interface UpdateProfilePayload {
  alias?: string;
  custom_status?: string;
}

export interface ChangePasswordPayload {
  current_password: string;
  new_password: string;
  confirm_password: string;
}

export interface PasswordChangeResponse {
  message: string;
}