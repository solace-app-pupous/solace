import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../../environments/environment';

export interface CalendarDay {
  date: string;
  dominant_mood: string | null;
  dominant_emoji: string | null;
  avg_intensity: number | null;
  entry_count: number;
}

export interface CalendarResponse {
  month: number;
  year: number;
  days_in_month: number;
  days_tracked: number;
  tracking_percentage: number;
  calendar: CalendarDay[];
}

export interface WeeklyTrend {
  week_start: string;
  week_end: string;
  entry_count: number;
  avg_intensity: number | null;
  dominant_mood: string | null;
  dominant_emoji: string | null;
}

export interface WeeklyResponse {
  weeks: WeeklyTrend[];
  period: string;
}

export interface MonthlyTrend {
  month: number;
  month_name: string;
  year: number;
  entry_count: number;
  avg_intensity: number | null;
  dominant_mood: string | null;
  dominant_emoji: string | null;
}

export interface MonthlyResponse {
  months: MonthlyTrend[];
}

export interface PatternResponse {
  total_entries: number;
  date_range: { from: string; to: string };
  mood_balance: {
    positive: number;
    negative: number;
    neutral: number;
    positive_percentage: number;
  };
  intensity_trend: {
    recent_avg: number;
    previous_avg: number;
    trend: string;  // 'improving' | 'stable' | 'increasing'
  };
  time_of_day: {
    morning: number;
    afternoon: number;
    evening: number;
    night: number;
    peak_time: string;
  };
  top_triggers: { trigger: string; count: number }[];
  insights: string[];
}

export interface MoodSummary {
  total_entries: number;
  streak: number;
  avg_intensity: number;
  distribution: { mood_type: string; emoji: string; count: number; percentage: number }[];
}

@Injectable({ providedIn: 'root' })
export class MoodAnalyticsService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  getCalendar(month: number, year: number): Observable<CalendarResponse> {
    const params = new HttpParams()
      .set('month', month.toString())
      .set('year', year.toString());
    return this.http.get<CalendarResponse>(`${this.api}/moods/calendar/`, { params });
  }

  getWeeklyTrends(): Observable<WeeklyResponse> {
    return this.http.get<WeeklyResponse>(`${this.api}/moods/trends/weekly/`);
  }

  getMonthlyTrends(): Observable<MonthlyResponse> {
    return this.http.get<MonthlyResponse>(`${this.api}/moods/trends/monthly/`);
  }

  getPatterns(): Observable<PatternResponse> {
    return this.http.get<PatternResponse>(`${this.api}/moods/patterns/`);
  }

  getSummary(days: number = 30): Observable<MoodSummary> {
    const params = new HttpParams().set('days', days.toString());
    return this.http.get<MoodSummary>(`${this.api}/moods/summary/`, { params });
  }
}