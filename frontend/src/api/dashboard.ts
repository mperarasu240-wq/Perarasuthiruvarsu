import client from './client';

export const getDashboardStats = () => client.get('/dashboard/stats');
export const getBloodGroupDistribution = () => client.get('/dashboard/blood-group-distribution');
export const getDonationTrends = () => client.get('/dashboard/donation-trends');
export const getRequestTrends = () => client.get('/dashboard/request-trends');
export const getRecentActivity = () => client.get('/dashboard/recent-activity');
