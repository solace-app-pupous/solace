export interface BreathingTechnique {
  id: number;
  name: string;
  description: string;
  category: string;
  difficulty: string;
  inhale_seconds: number;
  hold_seconds: number;
  exhale_seconds: number;
  hold_after_exhale: number;
  default_cycles: number;
  estimated_minutes: number;
  color_theme: string;
  emoji: string;
  tip: string;
  pattern_label: string;
  cycle_duration: number;
}

export interface BreathingSession {
  technique: number;
  cycles_completed: number;
  duration_seconds: number;
  mood_before?: string;
  mood_after?: string;
  notes?: string;
}

export interface SelfCareLog {
  id: number;
  date: string;
  ate_meals: boolean;
  took_vitamins: boolean;
  hydrated: boolean;
  enough_sleep: boolean;
  exercised: boolean;
  went_outside: boolean;
  connected_with_someone: boolean;
  notes: string;
  completion_score: number;
  checklist: ChecklistItem[];
  encouragement: string;
  created_at: string;
}

export interface ChecklistItem {
  item: string;
  done: boolean;
  emoji: string;
}

export interface DailyBundle {
  alias: string;
  time_of_day: string;
  mood_context: string;
  greeting: string;
  affirmation: string;
  quote: { text: string; author: string };
  nudge: string;
  encouragement: string;
}