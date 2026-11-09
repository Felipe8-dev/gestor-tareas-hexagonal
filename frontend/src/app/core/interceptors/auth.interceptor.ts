import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { AuthService } from '../services/auth.service';

// Endpoints that must stay reachable even with a stale/expired token in
// storage. DRF's JWT authentication rejects an invalid Authorization
// header *before* the view's AllowAny permission is ever checked, so
// attaching a bad token here would 401 registration/login themselves.
const PUBLIC_PATHS = ['/auth/register/', '/auth/token/'];

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = inject(AuthService).accessToken;
  const isPublicEndpoint = PUBLIC_PATHS.some((path) => req.url.includes(path));

  if (!token || isPublicEndpoint) {
    return next(req);
  }
  return next(req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }));
};
