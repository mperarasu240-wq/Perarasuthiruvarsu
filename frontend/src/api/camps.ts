import client from './client';

export const getCamps = (skip = 0, limit = 20) =>
  client.get(`/camps?skip=${skip}&limit=${limit}`);

export const getUpcomingCamps = () =>
  client.get('/camps/upcoming');

export const getCamp = (id: number) =>
  client.get(`/camps/${id}`);

export const registerForCamp = (id: number) =>
  client.post(`/camps/${id}/register`);
