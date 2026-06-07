import { Injectable, signal, computed } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from './api.service';
import {
  AuthTokens,
  LoginRequest,
  RegisterRequest,
  RegisterResponse,
  User,
} from '../models';

@Injectable({
  providedIn: 'root',
})
export class AuthService {
  private readonly TOKEN_KEY = 'solace_access_token';
  private readonly REFRESH_KEY = 'solace_refresh_token';

  // Signals for reactive state
  currentUser = signal<User | null>(null);
  isLoggedIn = computed(() => !!this.currentUser());
  isLoading = signal(false);

  constructor(
    private api: ApiService,
    private router: Router
  ) {
    // Check for existing token on startup
    if (this.getToken()) {
      this.loadProfile();
    }
  }

  // --- Token Management ---
  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY);
  }

  private setTokens(tokens: AuthTokens): void {
    localStorage.setItem(this.TOKEN_KEY, tokens.access);
    localStorage.setItem(this.REFRESH_KEY, tokens.refresh);
  }

  private clearTokens(): void {
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.REFRESH_KEY);
  }

  // --- Auth Actions ---
  login(credentials: LoginRequest) {
    this.isLoading.set(true);
    return this.api.post<AuthTokens>('/auth/login/', credentials);
  }

  handleLoginSuccess(tokens: AuthTokens): void {
    this.setTokens(tokens);
    this.loadProfile();
  }

  register(data: RegisterRequest) {
    return this.api.post<RegisterResponse>('/auth/register/', data);
  }

  logout(): void {
    this.clearTokens();
    this.currentUser.set(null);
    this.router.navigate(['/login']);
  }

  loadProfile(): void {
    this.api.get<User>('/auth/profile/').subscribe({
      next: (user) => {
        this.currentUser.set(user);
        this.isLoading.set(false);
      },
      error: () => {
        this.clearTokens();
        this.currentUser.set(null);
        this.isLoading.set(false);
      },
    });
  }

  refreshToken() {
    const refresh = localStorage.getItem(this.REFRESH_KEY);
    return this.api.post<AuthTokens>('/auth/token/refresh/', { refresh });
  }
}