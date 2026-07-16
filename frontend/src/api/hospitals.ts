import client from './client';

export const getHospitals = (skip = 0, limit = 20) =>
  client.get(`/hospitals?skip=${skip}&limit=${limit}`);

export const getHospital = (id: number) =>
  client.get(`/hospitals/${id}`);

export const updateHospital = (id: number, data: any) =>
  client.put(`/hospitals/${id}`, data);
