import client from './client';

export const findDonors = (requestId: number, maxDistance = 50, maxResults = 20) =>
  client.post(`/match/find-donors?request_id=${requestId}&max_distance=${maxDistance}&max_results=${maxResults}`);

export const getMatchResults = (requestId: number) =>
  client.get(`/match/results/${requestId}`);
