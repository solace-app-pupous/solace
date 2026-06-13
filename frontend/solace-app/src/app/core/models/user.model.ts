export interface User {
  id: number;
  alias: string;
  display_name: string;
  avatar: string;
  avatar_emoji: string;
  user_type: string;
  status: string;
  custom_status: string;
  bio: string;
  theme: string;
  is_verified: boolean;
  is_staff: boolean;  
  consent_given: boolean;
  consent_date: string | null;
  data_sharing_mood: boolean;
  data_sharing_journal: boolean;
  notify_mood_reminder: boolean;
  notify_journal_nudge: boolean;
  notify_selfcare_reminder: boolean;
  notify_community_messages: boolean;
  notify_affirmations: boolean;
  last_mood_checkin: string | null;
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
  password_confirm: string;
  user_type: string;
  pup_student_id?: string;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface RegisterResponse {
  message: string;
  alias: string;
  user_type: string;
}