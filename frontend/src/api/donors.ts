import client from './client';

export const getDonors = (skip = 0, limit = 20) =>
  client.get(`/donors?skip=${skip}&limit=${limit}`);

export const getDonor = (id: number) =>
  client.get(`/donors/${id}`);

export const updateDonor = (id: number, data: any) =>
  client.put(`/donors/${id}`, data);

export const getDonorDonations = (id: number) =>
  client.get(`/donors/${id}/donations`);

export const getDonorEligibility = (id: number) =>
  client.get(`/donors/${id}/eligibility`);
