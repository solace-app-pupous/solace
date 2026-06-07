export interface MoodEntry {
  id: number;
  mood: string;
  mood_display: string;
  intensity: number;
  note: string;
  triggers: string;
  time_ago: string;
  created_at: string;
}

export interface MoodCheckIn {
  mood: string;
  intensity: number;
  note?: string;
  triggers?: string;
}

export interface MoodSummary {
  period_days: number;
  total_entries: number;
  average_intensity: number;
  dominant_mood: string;
  mood_distribution: Record<string, number>;
  current_streak: number;
  daily_breakdown: DailyBreakdown[];
}

export interface DailyBreakdown {
  date: string;
  count: number;
  avg_intensity: number;
}

export interface MoodCalendar {
  month: number;
  year: number;
  days_in_month: number;
  days_tracked: number;
  tracking_percentage: number;
  calendar: CalendarDay[];
}

export interface CalendarDay {
  date: string;
  entries: CalendarEntry[];
  dominant_mood: string;
  avg_intensity: number;
  count: number;
}

export interface CalendarEntry {
  id: number;
  mood: string;
  mood_display: string;
  intensity: number;
  time: string;
}

export const MOOD_CHOICES = [
  { value: 'happy', label: 'Happy', emoji: '😊' },
  { value: 'calm', label: 'Calm', emoji: '😌' },
  { value: 'grateful', label: 'Grateful', emoji: '🙏' },
  { value: 'hopeful', label: 'Hopeful', emoji: '🌱' },
  { value: 'neutral', label: 'Neutral', emoji: '😐' },
  { value: 'tired', label: 'Tired', emoji: '😴' },
  { value: 'sad', label: 'Sad', emoji: '😢' },
  { value: 'anxious', label: 'Anxious', emoji: '😰' },
  { value: 'lonely', label: 'Lonely', emoji: '🥺' },
  { value: 'frustrated', label: 'Frustrated', emoji: '😤' },
  { value: 'angry', label: 'Angry', emoji: '😡' },
  { value: 'overwhelmed', label: 'Overwhelmed', emoji: '😵' },
];