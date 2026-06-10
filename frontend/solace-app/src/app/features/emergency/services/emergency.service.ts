import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, map } from 'rxjs';
import { environment } from '../../../../environments/environment';

export interface CrisisHotline {
  id: number;
  name: string;
  organization: string;
  phone: string;
  description: string;
  website: string;
  is_24_7: boolean;
}

export interface EmergencyContact {
  id: number;
  name: string;
  relationship: string;
  phone: string;
  email: string;
  is_primary: boolean;
  created_at: string;
}

export interface PanicResponse {
  message: string;
  priority_contact: any;
  hotlines: CrisisHotline[];
  personal_contacts: EmergencyContact[];
  safety_message: string;
}

@Injectable({ providedIn: 'root' })
export class EmergencyService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  getHotlines(): Observable<CrisisHotline[]> {
    return this.http.get<any>(`${this.api}/emergency/hotlines/`).pipe(
      map((res) => Array.isArray(res) ? res : (res.results || res.hotlines || []))
    );
  }

  panic(): Observable<PanicResponse> {
    return this.http.get<PanicResponse>(`${this.api}/emergency/panic/`);
  }

  getContacts(): Observable<EmergencyContact[]> {
    return this.http.get<any>(`${this.api}/emergency/contacts/`).pipe(
      map((res) => Array.isArray(res) ? res : (res.results || []))
    );
  }

  addContact(data: Partial<EmergencyContact>): Observable<EmergencyContact> {
    return this.http.post<EmergencyContact>(`${this.api}/emergency/contacts/`, data);
  }

  updateContact(id: number, data: Partial<EmergencyContact>): Observable<EmergencyContact> {
    return this.http.patch<EmergencyContact>(`${this.api}/emergency/contacts/${id}/`, data);
  }

  deleteContact(id: number): Observable<any> {
    return this.http.delete(`${this.api}/emergency/contacts/${id}/`);
  }
}
