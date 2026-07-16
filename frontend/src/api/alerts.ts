import client from './client';

export const sendAlerts = (requestId: number, donorIds: number[], message?: string) =>
  client.post('/alerts/send', { request_id: requestId, donor_ids: donorIds, message });

export const getAlerts = () => client.get('/alerts');

export const getDonorAlerts = (donorId: number) =>
  client.get(`/alerts/donor/${donorId}`);
