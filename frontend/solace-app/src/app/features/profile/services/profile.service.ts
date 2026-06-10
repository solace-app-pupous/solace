// ============================================
// 🔧 Profile Service — Solace Chapter 2.12
// Handles profile API calls
// ============================================

import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../../environments/environment';
import {
  UserProfile,
  UpdateProfilePayload,
  ChangePasswordPayload,
  PasswordChangeResponse
} from '../models/profile.model';

@Injectable({ providedIn: 'root' })
export class ProfileService {
  private http = inject(HttpClient);
  private baseUrl = `${environment.apiUrl}/auth`;

  /** GET current user profile */
  getProfile(): Observable<UserProfile> {
    return this.http.get<UserProfile>(`${this.baseUrl}/profile/`);
  }

  /** PATCH update alias & custom status */
  updateProfile(payload: UpdateProfilePayload): Observable<UserProfile> {
    return this.http.patch<UserProfile>(`${this.baseUrl}/profile/`, payload);
  }

  /** POST change password */
  changePassword(payload: ChangePasswordPayload): Observable<PasswordChangeResponse> {
    return this.http.post<PasswordChangeResponse>(
      `${this.baseUrl}/change-password/`,
      payload
    );
  }

  /** POST upload avatar */
  uploadAvatar(file: File): Observable<UserProfile> {
    const formData = new FormData();
    formData.append('avatar', file);
    return this.http.post<UserProfile>(`${this.baseUrl}/profile/avatar/`, formData);
  }

  /** DELETE remove avatar */
  removeAvatar(): Observable<UserProfile> {
    return this.http.delete<UserProfile>(`${this.baseUrl}/profile/avatar/`);
  }
}