// ============================================
// 🔧 Privacy Service — Solace Chapter 2.13
// Handles all privacy & consent API calls
// ============================================

import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../../environments/environment';
import {
  PrivacyDashboard,
  ConsentRecord,
  ConsentUpdatePayload,
  ConsentUpdateResponse,
  ExportDataResponse,
  DeleteDataResponse
} from '../models/privacy.model';

@Injectable({ providedIn: 'root' })
export class PrivacyService {
  private http = inject(HttpClient);
  private baseUrl = `${environment.apiUrl}/auth/privacy`;

  /** GET privacy dashboard — consent status + data summary */
  getDashboard(): Observable<PrivacyDashboard> {
    return this.http.get<PrivacyDashboard>(`${this.baseUrl}/`);
  }

  /** POST update consent — give or withdraw */
  updateConsent(payload: ConsentUpdatePayload): Observable<ConsentUpdateResponse> {
    return this.http.post<ConsentUpdateResponse>(`${this.baseUrl}/consent/`, payload);
  }

  /** GET consent history — full audit trail */
  getConsentHistory(): Observable<ConsentRecord[]> {
    return this.http.get<ConsentRecord[]>(`${this.baseUrl}/history/`);
  }

  /** GET export all user data */
  exportData(): Observable<ExportDataResponse> {
    return this.http.get<ExportDataResponse>(`${this.baseUrl}/export/`);
  }

  /** DELETE all user data */
  deleteAllData(): Observable<DeleteDataResponse> {
    return this.http.delete<DeleteDataResponse>(`${this.baseUrl}/delete-all/`);
  }
}