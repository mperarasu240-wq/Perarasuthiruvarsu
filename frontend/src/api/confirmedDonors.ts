import client from './client';

export const getConfirmedDonors = (requestId: number) =>
  client.get(`/confirmed-donors/${requestId}`);

export const confirmDonor = (requestId: number, donorId: number, notes?: string) =>
  client.post(`/confirmed-donors/${requestId}/confirm?donor_id=${donorId}${notes ? `&notes=${notes}` : ''}`);

export const updateConfirmedStatus = (id: number, status: string) =>
  client.put(`/confirmed-donors/${id}/status`, { status });

export const getDonorConfirmed = (donorId: number) =>
  client.get(`/confirmed-donors/donor/${donorId}`);
