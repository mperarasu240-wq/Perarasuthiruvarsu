import client from './client';
import type { Donation } from '../types';

export const getDonations = (skip = 0, limit = 20) =>
  client.get(`/donations?skip=${skip}&limit=${limit}`);

export const createDonation = (data: Partial<Donation>) =>
  client.post('/donations', data);

export const updateDonationStatus = (id: number, status: string) =>
  client.put(`/donations/${id}/status`, { status });

export const getDonationHistory = () =>
  client.get('/donations/history');
