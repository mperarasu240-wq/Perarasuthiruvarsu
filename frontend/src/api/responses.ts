import client from './client';

export const acceptAlert = (alertId: number, estimatedArrival?: number, notes?: string) =>
  client.post(`/responses/${alertId}/accept`, { estimated_arrival_minutes: estimatedArrival, notes });

export const declineAlert = (alertId: number) =>
  client.post(`/responses/${alertId}/decline`);

export const getResponses = (requestId: number) =>
  client.get(`/responses/${requestId}`);
