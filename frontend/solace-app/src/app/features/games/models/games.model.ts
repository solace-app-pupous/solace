// ============================================
// 🎮 Games Models — Solace Phase 3
// Wellness Games data structures
// ============================================

export interface GameCard {
  id: string;
  name: string;
  icon: string;
  description: string;
  color: string;
  route: string;
  difficulty: 'Easy' | 'Medium' | 'Chill';
  tag: string;
}

export interface GameScore {
  gameId: string;
  score: number;
  playedAt: Date;
  duration: number;
}