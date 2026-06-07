// ============================================================
// 🌿 SOLACE — Dashboard Models
// Chapter 2.5: The Heart of Solace
// ============================================================

export interface DashboardResponse {
  greeting: DashboardGreeting;
  affirmation: DashboardAffirmation;
  quote: DashboardQuote;
  nudge: DashboardNudge;
  encouragement: DashboardEncouragement;
  profile: DashboardProfile;
  mood: DashboardMood;
  journal: DashboardJournal;
  selfcare: DashboardSelfCare;
  breathing: DashboardBreathing;
  emergency: DashboardEmergency;
  quick_actions: QuickAction[];
  closing: string;
}

export interface DashboardGreeting {
  message: string;
  emoji: string;
  time_of_day: string;
}

export interface DashboardAffirmation {
  message: string;
  category: string;
}

export interface DashboardQuote {
  message: string;
  author: string;
}

export interface DashboardNudge {
  message: string;
  emoji: string;
  category: string;
}

export interface DashboardEncouragement {
  message: string;
  mood_specific: boolean;
}

export interface DashboardProfile {
  alias: string;
  avatar: string;
  avatar_emoji: string;
  display_name: string;
  status: string;
  custom_status: string;
  theme_preference: string;
  member_since: string;
  consent_given: boolean;
}

export interface DashboardMood {
  latest: LatestMood | null;
  today_count: number;
  streak: number;
  total_entries: number;
}

export interface LatestMood {
  mood_type: string;
  emoji: string;
  intensity: number;
  note: string;
  time_ago: string;
  created_at: string;
}

export interface DashboardJournal {
  latest: LatestJournal | null;
  total_entries: number;
  total_words: number;
  favorites_count: number;
}

export interface LatestJournal {
  id: number;
  title: string;
  content_preview: string;
  mood_tag: string;
  mood_emoji: string;
  word_count: number;
  is_favorite: boolean;
  time_ago: string;
}

export interface DashboardSelfCare {
  today_score: number;
  total_items: number;
  items_completed: string[];
  items_remaining: string[];
  encouragement: string;
  streak: number;
  logged_today: boolean;
}

export interface DashboardBreathing {
  last_session: LastBreathingSession | null;
  total_sessions: number;
  total_minutes: number;
  favorite_technique: string | null;
}

export interface LastBreathingSession {
  technique_name: string;
  technique_emoji: string;
  duration_display: string;
  cycles_completed: number;
  mood_before: string;
  mood_after: string;
  mood_improved: boolean;
  time_ago: string;
}

export interface DashboardEmergency {
  primary_contact: string | null;
  primary_contact_phone: string | null;
  personal_contacts_count: number;
  hotlines_count: number;
}

export interface QuickAction {
  label: string;
  icon: string;
  route: string;
}