import axios from "axios";

import type { AuthResponse, LoginCredentials } from "../types/authTypes";

export const api = axios.create ({
    baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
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

export const login = async (credentials: LoginCredentials) => {
    const formData = new URLSearchParams();
    formData.append('username', credentials.email);
    formData.append('password', credentials.password);
    const response = await api.post<AuthResponse>('/auth/login', formData, {
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
    })
    return response.data;
};