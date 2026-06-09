import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../../environments/environment';

export interface JournalEntry {
  id: number;
  title: string;
  content: string;
  content_preview?: string;
  mood_tag: string | null;
  mood_emoji?: string;
  is_favorite: boolean;
  word_count: number;
  created_at: string;
  updated_at: string;
  time_ago?: string;
}

export interface JournalListResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: JournalEntry[];
}

export interface JournalStats {
  total_entries: number;
  total_words: number;
  avg_words: number;
  favorites_count: number;
  mood_distribution: { mood_tag: string; count: number }[];
  entries_this_week: number;
  entries_this_month: number;
}

export interface JournalCreatePayload {
  title: string;
  content: string;
  mood_tag?: string;
}

@Injectable({ providedIn: 'root' })
export class JournalService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  list(params?: {
    search?: string;
    mood_tag?: string;
    is_favorite?: boolean;
    page?: number;
  }): Observable<JournalListResponse> {
    let httpParams = new HttpParams();
    if (params?.search) httpParams = httpParams.set('search', params.search);
    if (params?.mood_tag) httpParams = httpParams.set('mood_tag', params.mood_tag);
    if (params?.is_favorite) httpParams = httpParams.set('is_favorite', 'true');
    if (params?.page) httpParams = httpParams.set('page', params.page.toString());
    return this.http.get<JournalListResponse>(`${this.api}/journals/list/`, { params: httpParams });
  }

  get(id: number): Observable<JournalEntry> {
    return this.http.get<JournalEntry>(`${this.api}/journals/${id}/`);
  }

  create(data: JournalCreatePayload): Observable<JournalEntry> {
    return this.http.post<JournalEntry>(`${this.api}/journals/`, data);
  }

  update(id: number, data: Partial<JournalCreatePayload>): Observable<JournalEntry> {
    return this.http.patch<JournalEntry>(`${this.api}/journals/${id}/update/`, data);
  }

  delete(id: number): Observable<any> {
    return this.http.delete(`${this.api}/journals/${id}/delete/`);
  }

  toggleFavorite(id: number): Observable<any> {
    return this.http.patch(`${this.api}/journals/${id}/favorite/`, {});
  }

  favorites(): Observable<JournalEntry[]> {
    return this.http.get<JournalEntry[]>(`${this.api}/journals/favorites/`);
  }

  stats(): Observable<JournalStats> {
    return this.http.get<JournalStats>(`${this.api}/journals/stats/`);
  }
}