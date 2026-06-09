// ============================================================
// 🌿 SOLACE — Mood Models
// Chapter 2.6: "Every feeling is valid."
// ============================================================

export interface MoodType {
  key: string;
  label: string;
  emoji: string;
  color: string;
  category: 'positive' | 'neutral' | 'negative';
}

export interface MoodCheckinRequest {
  mood_type: string;
  intensity: number;
  note?: string;
  triggers?: string[];
}

export interface MoodEntry {
  id: number;
  mood_type: string;
  emoji: string;
  intensity: number;
  note: string;
  triggers: string[];
  time_ago: string;
  created_at: string;
}

export interface MoodCheckinResponse {
  id: number;
  mood_type: string;
  emoji: string;
  intensity: number;
  note: string;
  triggers: string[];
  message: string;
  created_at: string;
}

export interface MoodTodayResponse {
  date: string;
  count: number;
  entries: MoodEntry[];
}

// All 12 Solace mood types
export const MOOD_TYPES: MoodType[] = [
  { key: 'happy',     label: 'Happy',     emoji: '😊', color: '#FFD54F', category: 'positive' },
  { key: 'grateful',  label: 'Grateful',  emoji: '🙏', color: '#81C784', category: 'positive' },
  { key: 'calm',      label: 'Calm',      emoji: '😌', color: '#80DEEA', category: 'positive' },
  { key: 'hopeful',   label: 'Hopeful',   emoji: '🌟', color: '#FFF176', category: 'positive' },
  { key: 'energetic', label: 'Energetic', emoji: '⚡', color: '#FFB74D', category: 'positive' },
  { key: 'loved',     label: 'Loved',     emoji: '🥰', color: '#F48FB1', category: 'positive' },
  { key: 'tired',     label: 'Tired',     emoji: '😴', color: '#B0BEC5', category: 'neutral' },
  { key: 'anxious',   label: 'Anxious',   emoji: '😰', color: '#CE93D8', category: 'negative' },
  { key: 'sad',       label: 'Sad',       emoji: '😢', color: '#90CAF9', category: 'negative' },
  { key: 'stressed',  label: 'Stressed',  emoji: '😫', color: '#EF9A9A', category: 'negative' },
  { key: 'angry',     label: 'Angry',     emoji: '😠', color: '#E57373', category: 'negative' },
  { key: 'lonely',    label: 'Lonely',    emoji: '🥺', color: '#B39DDB', category: 'negative' },
];

export const TRIGGER_OPTIONS: string[] = [
  'School', 'Exams', 'Work', 'Sleep', 'Family',
  'Friends', 'Relationships', 'Health', 'Money',
  'Social Media', 'Weather', 'Exercise', 'Food',
  'News', 'Alone Time', 'Music', 'Other'
];

export const INTENSITY_LABELS: { [key: number]: string } = {
  1: 'Barely there',
  2: 'A little',
  3: 'Moderate',
  4: 'Quite a lot',
  5: 'Very intense'
};