export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface TokenPair {
  access: string;
  refresh: string;
}

export interface AuthenticatedUser {
  id: number;
  username: string;
  email: string;
}
