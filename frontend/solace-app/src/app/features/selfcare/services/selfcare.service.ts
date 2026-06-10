import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, map } from 'rxjs';
import { environment } from '../../../../environments/environment';

export interface SelfCareItem {
  key: string;
  label: string;
  emoji: string;
  checked: boolean;
}

export interface SelfCareToday {
  id: number | null;
  date: string;
  hasLogged: boolean;
  items: SelfCareItem[];
  score: number;
  total: number;
  notes: string;
  encouragement: string;
}

export interface SelfCareWeekDay {
  date: string;
  day: string;
  status: string;
  score: number | null;
}

export interface SelfCareWeekly {
  days: SelfCareWeekDay[];
  days_completed: number;
  total_score: number;
}

export interface SelfCareStats {
  total_logs: number;
  current_streak: number;
  average_score: number;
  perfect_days: number;
  strongest_habit: string | null;
  weakest_habit: string | null;
  item_completion_rates: Record<string, { completed: number; rate: string }>;
  insights: string[];
}

const FIELD_MAP: { key: string; label: string }[] = [
  { key: 'ate_meals', label: 'Ate meals' },
  { key: 'took_vitamins', label: 'Took vitamins/meds' },
  { key: 'hydrated', label: 'Drank enough water' },
  { key: 'enough_sleep', label: 'Got enough sleep' },
  { key: 'exercised', label: 'Moved/exercised' },
  { key: 'went_outside', label: 'Went outside' },
  { key: 'connected_with_someone', label: 'Connected with someone' },
];

@Injectable({ providedIn: 'root' })
export class SelfcareService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  getToday(): Observable<SelfCareToday> {
    return this.http.get<any>(`${this.api}/wellness/selfcare/today/`).pipe(
      map((res) => this.transformTodayResponse(res))
    );
  }

  saveToday(items: Record<string, boolean>, notes?: string): Observable<SelfCareToday> {
    const payload = { ...items, notes: notes || '' };
    return this.http.post<any>(`${this.api}/wellness/selfcare/today/`, payload).pipe(
      map((res) => this.transformTodayResponse(res.log || res))
    );
  }

  updateToday(items: Record<string, boolean>, notes?: string): Observable<SelfCareToday> {
    const payload = { ...items, notes: notes || '' };
    return this.http.patch<any>(`${this.api}/wellness/selfcare/today/`, payload).pipe(
      map((res) => this.transformTodayResponse(res.log || res))
    );
  }

  getWeekly(): Observable<SelfCareWeekly> {
    return this.http.get<any>(`${this.api}/wellness/selfcare/weekly/`);
  }

  getStats(): Observable<SelfCareStats> {
    return this.http.get<any>(`${this.api}/wellness/selfcare/stats/`);
  }

  getHistory(): Observable<any> {
    return this.http.get(`${this.api}/wellness/selfcare/history/`);
  }

  private transformTodayResponse(res: any): SelfCareToday {
    const checklist: any[] = res.checklist || [];
    const items: SelfCareItem[] = checklist.map((c: any, i: number) => ({
      key: FIELD_MAP[i]?.key || `item_${i}`,
      label: c.item,
      emoji: c.emoji,
      checked: !!c.done,
    }));
    const score = items.filter((i) => i.checked).length;
    return {
      id: res.id || null,
      date: res.date || new Date().toISOString().split('T')[0],
      hasLogged: res.has_logged !== false && !!res.id,
      items,
      score,
      total: items.length || 7,
      notes: res.notes || '',
      encouragement: res.encouragement || '',
    };
  }
}
