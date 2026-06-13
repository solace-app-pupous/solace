export interface AdminDashboard {
  overview: AdminOverview;
  mood_stats: MoodStats;
  journal_stats: JournalStats;
  wellness_stats: WellnessStats;
  recent_users: RecentUser[];
  user_types: UserTypeCount[];
  generated_at: string;
}

export interface AdminOverview {
  total_users: number;
  active_today: number;
  new_users_week: number;
  new_users_month: number;
  total_moods: number;
  total_journals: number;
  total_words: number;
}

export interface MoodStats {
  today: number;
  this_week: number;
  top_moods: { mood: string; count: number }[];
}

export interface JournalStats {
  today: number;
  this_week: number;
}

export interface WellnessStats {
  selfcare_logs_today: number;
  selfcare_total: number;
  selfcare_avg_score: number;
  breathing_sessions: number;
  breathing_minutes: number;
}

export interface RecentUser {
  id: number;
  username: string;
  alias: string;
  user_type: string;
  date_joined: string;
  is_staff: boolean;
}

export interface UserTypeCount {
  user_type: string;
  count: number;
}
