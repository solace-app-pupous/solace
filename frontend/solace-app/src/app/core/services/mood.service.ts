// ============================================================
// 🌿 SOLACE — Mood Service
// Chapter 2.6: Mood Check-In API
// ============================================================

import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { MoodCheckinRequest, MoodCheckinResponse, MoodTodayResponse, MoodEntry } from '../models/mood.model';

@Injectable({
  providedIn: 'root'
})
export class MoodService {
  private http = inject(HttpClient);
  private baseUrl = `${environment.apiUrl}/moods`;

  /** POST /api/moods/checkin/ */
  checkin(data: MoodCheckinRequest): Observable<MoodCheckinResponse> {
    return this.http.post<MoodCheckinResponse>(`${this.baseUrl}/checkin/`, data);
  }

  /** GET /api/moods/today/ */
  getToday(): Observable<MoodTodayResponse> {
    return this.http.get<MoodTodayResponse>(`${this.baseUrl}/today/`);
  }

  /** GET /api/moods/latest/ */
  getLatest(): Observable<MoodEntry> {
    return this.http.get<MoodEntry>(`${this.baseUrl}/latest/`);
  }

  /** GET /api/moods/history/?days=N */
  getHistory(days: number = 30): Observable<any> {
    return this.http.get(`${this.baseUrl}/history/`, { params: { days: days.toString() } });
  }

  /** GET /api/moods/summary/?days=N */
  getSummary(days: number = 7): Observable<any> {
    return this.http.get(`${this.baseUrl}/summary/`, { params: { days: days.toString() } });
  }

  /** GET /api/moods/calendar/?month=M&year=Y */
  getCalendar(month: number, year: number): Observable<any> {
    return this.http.get(`${this.baseUrl}/calendar/`, { params: { month: month.toString(), year: year.toString() } });
  }

  /** GET /api/moods/trends/weekly/ */
  getWeeklyTrends(): Observable<any> {
    return this.http.get(`${this.baseUrl}/trends/weekly/`);
  }

  /** GET /api/moods/trends/monthly/ */
  getMonthlyTrends(): Observable<any> {
    return this.http.get(`${this.baseUrl}/trends/monthly/`);
  }

  /** GET /api/moods/patterns/ */
  getPatterns(): Observable<any> {
    return this.http.get(`${this.baseUrl}/patterns/`);
  }
}