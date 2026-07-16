import client from './client';

export const getInventory = (skip = 0, limit = 20) =>
  client.get(`/inventory?skip=${skip}&limit=${limit}`);

export const getInventorySummary = () =>
  client.get('/inventory/summary');

export const getInventoryByGroup = (group: string) =>
  client.get(`/inventory/blood-group/${group}`);
