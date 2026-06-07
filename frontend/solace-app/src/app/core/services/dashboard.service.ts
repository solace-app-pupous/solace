// ============================================================
// 🌿 SOLACE — Dashboard Service
// Chapter 2.5: One call, one experience
// ============================================================

import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, catchError, of } from 'rxjs';
import { environment } from '../../../environments/environment';
import { DashboardResponse } from '../models/dashboard.model';

@Injectable({
  providedIn: 'root'
})
export class DashboardService {
  private http = inject(HttpClient);
  private apiUrl = `${environment.apiUrl}/api/dashboard/`;

  /**
   * Fetch the complete dashboard data — one call, entire Solace experience.
   * This calls the Phase 1 Ch 1.15 Grand Dashboard endpoint.
   */
  getDashboard(): Observable<DashboardResponse> {
    return this.http.get<DashboardResponse>(this.apiUrl).pipe(
      catchError(error => {
        console.error('🌿 Dashboard fetch failed:', error);
        throw error;
      })
    );
  }
}