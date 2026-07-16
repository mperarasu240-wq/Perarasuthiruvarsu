import client from './client';

export const login = (email: string, password: string) =>
  client.post('/auth/login', { email, password });

export const register = (email: string, password: string, role: string) =>
  client.post('/auth/register', { email, password, role });

export const getMe = () => client.get('/auth/me');

export const refreshToken = (refresh_token: string) =>
  client.post('/auth/refresh', { refresh_token });
