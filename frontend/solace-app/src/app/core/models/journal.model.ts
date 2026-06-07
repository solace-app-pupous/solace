export interface JournalEntry {
  id: number;
  title: string;
  content: string;
  content_preview?: string;
  mood_tag: string;
  word_count: number;
  is_favorite: boolean;
  time_ago: string;
  created_at: string;
  updated_at: string;
}

export interface JournalCreate {
  title: string;
  content: string;
  mood_tag?: string;
  is_favorite?: boolean;
}

export interface JournalStats {
  total_entries: number;
  total_words: number;
  average_words_per_entry: number;
  favorites_count: number;
  top_mood_tags: { mood_tag: string; count: number }[];
}