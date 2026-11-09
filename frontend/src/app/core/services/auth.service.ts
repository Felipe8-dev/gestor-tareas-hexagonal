import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { LoginRequest, RegisterRequest, TokenPair } from '../models/auth.model';

const ACCESS_TOKEN_KEY = 'taskflow_access_token';
const REFRESH_TOKEN_KEY = 'taskflow_refresh_token';

/**
 * Authentication is treated as a supporting/infrastructure concern
 * (see backend docs/ARQUITECTURA.md), so a single concrete service is
 * used here instead of a port + adapter pair -- there is only one
 * real way to authenticate against this API.
 */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = `${environment.apiBaseUrl}/auth`;

  private readonly accessTokenSignal = signal<string | null>(localStorage.getItem(ACCESS_TOKEN_KEY));
  readonly isAuthenticated = computed(() => this.accessTokenSignal() !== null);

  get accessToken(): string | null {
    return this.accessTokenSignal();
  }

  login(request: LoginRequest): Observable<TokenPair> {
    return this.http
      .post<TokenPair>(`${environment.apiBaseUrl}/auth/token/`, request)
      .pipe(tap((tokens) => this.storeTokens(tokens)));
  }

  register(request: RegisterRequest): Observable<{ id: number; username: string; email: string }> {
    return this.http.post<{ id: number; username: string; email: string }>(`${this.baseUrl}/register/`, request);
  }

  logout(): void {
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
    this.accessTokenSignal.set(null);
  }

  private storeTokens(tokens: TokenPair): void {
    localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access);
    localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh);
    this.accessTokenSignal.set(tokens.access);
  }
}
