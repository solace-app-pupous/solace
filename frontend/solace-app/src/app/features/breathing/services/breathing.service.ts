import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../../environments/environment';

export interface BreathingTechnique {
  id: number;
  name: string;
  emoji: string;
  description: string;
  category: string;
  difficulty: string;
  inhale_seconds: number;
  hold_seconds: number;
  exhale_seconds: number;
  hold_after_exhale_seconds: number;
  recommended_cycles: number;
  pattern_display: string;
}

export interface BreathingSession {
  id: number;
  technique_name: string;
  technique_emoji: string;
  cycles_completed: number;
  duration_seconds: number;
  duration_display: string;
  mood_before: string | null;
  mood_after: string | null;
  mood_before_emoji: string | null;
  mood_after_emoji: string | null;
  notes: string;
  created_at: string;
  time_ago: string;
}

export interface BreathingStats {
  total_sessions: number;
  total_minutes: number;
  total_cycles: number;
  favorite_technique: string | null;
  mood_improvement_rate: number;
  streak: number;
  sessions_this_week: number;
}

export interface SessionCreatePayload {
  technique: number;
  cycles_completed: number;
  duration_seconds: number;
  mood_before?: string;
  mood_after?: string;
  notes?: string;
}

@Injectable({ providedIn: 'root' })
export class BreathingService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  getTechniques(category?: string): Observable<BreathingTechnique[]> {
    let params = new HttpParams();
    if (category) params = params.set('category', category);
    return this.http.get<BreathingTechnique[]>(
      `${this.api}/wellness/breathing/techniques/`,
      { params }
    );
  }

  getTechnique(id: number): Observable<BreathingTechnique> {
    return this.http.get<BreathingTechnique>(
      `${this.api}/wellness/breathing/techniques/${id}/`
    );
  }

  completeSession(data: SessionCreatePayload): Observable<any> {
    return this.http.post(`${this.api}/wellness/breathing/sessions/`, data);
  }

  getSessions(): Observable<BreathingSession[]> {
    return this.http.get<BreathingSession[]>(
      `${this.api}/wellness/breathing/sessions/`
    );
  }

  getStats(): Observable<BreathingStats> {
    return this.http.get<BreathingStats>(
      `${this.api}/wellness/breathing/stats/`
    );
  }
}