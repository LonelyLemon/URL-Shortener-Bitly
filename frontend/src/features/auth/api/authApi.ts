import axios from "axios";

import type { LoginCredentials, LoginVerify } from "../types/authTypes";

export const api = axios.create ({
    baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
    withCredentials: true,
});

api.interceptors.request.use(async (config) => {
    let token = localStorage.getItem('access_token');
    if (token) {
        console.log('Token:', token);
        console.log('Authorization Header:', `Bearer ${token}`);
        config.headers["Authorization"] = `Bearer ${token}`;
        try {
          const payload = JSON.parse(atob(token.split('.')[1]));
          const expiry = payload.exp * 1000;
          if (Date.now() >= expiry) {
            const refreshToken = localStorage.getItem('refresh_token');
            if (refreshToken) {
              const response = await axios.post(`${import.meta.env.VITE_API_BASE_URL}/auth/refresh`, { refresh_token: refreshToken }, { headers: { 'Content-Type': 'application/json' } });
              token = response.data.access_token;
              localStorage.setItem('access_token', response.data.access_token);
            } else {
              throw new Error('No refresh token available');
            }
          }
        } catch (error) {
          console.error('Token refresh error:', error);
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
        }
    }
    return config;
});

export type LoginResponse = 
  | { otp_required: true; user_id: string }
  | { access_token: string; refresh_token: string; token_type: "bearer" };

export const login = async (payload: LoginCredentials): Promise<LoginResponse> => {
    const formData = new URLSearchParams();
    formData.set('username', payload.email.trim().toLowerCase());
    formData.set('password', payload.password);
    const response = await api.post('/auth/login', formData, {
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
    });
    return response.data as LoginResponse;
};

export const loginVerify = async (payload: LoginVerify): Promise<{ access_token: string; refresh_token: string; token_type: "bearer" }> => {
  const response = await api.post("/auth/login-verify", payload);
  return response.data;
}

export const refreshAccess = async (refresh_token: string): Promise<{ access_token: string; token_type: string}> => {
  const response = await fetch("/auth/refresh", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token }),
  });
  if (!response.ok) throw new Error("Refresh failed");
  return response.json();
}