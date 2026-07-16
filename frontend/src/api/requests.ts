import client from './client';
import type { BloodRequest } from '../types';

export const getRequests = (skip = 0, limit = 20) =>
  client.get(`/requests?skip=${skip}&limit=${limit}`);

export const createRequest = (data: Partial<BloodRequest>) =>
  client.post('/requests', data);

export const getRequest = (id: number) =>
  client.get(`/requests/${id}`);

export const updateRequestStatus = (id: number, status: string) =>
  client.put(`/requests/${id}/status`, { status });

export const markEmergency = (id: number) =>
  client.post(`/requests/${id}/emergency`);
