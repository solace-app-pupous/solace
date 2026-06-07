export interface Dashboard {
  greeting: string;
  affirmation: string;
  time_of_day: string;
  profile: DashboardProfile;
  mood: DashboardMood;
  journal: DashboardJournal;
  selfcare: DashboardSelfCare;
  breathing: DashboardBreathing;
  emergency: DashboardEmergency;
  quick_actions: QuickAction[];
  message: string;
}

export interface DashboardProfile {
  alias: string;
  avatar: string;
  avatar_emoji: string;
  user_type: string;
  status: string;
  custom_status: string;
  theme: string;
  consent_given: boolean;
}

export interface DashboardMood {
  has_checked_in_today: boolean;
  today_count: number;
  latest: {
    mood: string;
    mood_display: string;
    intensity: number;
    time_ago: string;
  } | null;
  week_average_intensity: number | null;
  week_entries: number;
  current_streak: number;
}

export interface DashboardJournal {
  total_entries: number;
  total_words: number;
  favorites_count: number;
  latest: {
    title: string;
    mood_tag: string;
    time_ago: string;
  } | null;
}

export interface DashboardSelfCare {
  has_logged_today: boolean;
  completion_score: number;
  max_score: number;
  current_streak: number;
  checklist?: Record<string, boolean>;
  message?: string;
}

export interface DashboardBreathing {
  total_sessions: number;
  total_minutes: number;
  total_cycles: number;
}

export interface DashboardEmergency {
  personal_contacts_count: number;
  primary_contact: {
    name: string;
    phone: string;
  } | null;
  hotlines_available: number;
  panic_button_url: string;
}

export interface QuickAction {
  action: string;
  label: string;
  emoji: string;
  url: string;
}