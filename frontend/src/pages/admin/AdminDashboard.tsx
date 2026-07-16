import React, { useEffect, useState } from 'react';
import { getDashboardStats, getBloodGroupDistribution, getRecentActivity } from '../../api/dashboard';
import type { DashboardStats } from '../../types';

const AdminDashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [distribution, setDistribution] = useState<any[]>([]);

  useEffect(() => {
    getDashboardStats().then((r) => setStats(r.data));
    getBloodGroupDistribution().then((r) => setDistribution(r.data));
  }, []);

  const cards = [
    { label: 'Total Donors', value: stats?.total_donors, color: 'bg-blue-500' },
    { label: 'Total Hospitals', value: stats?.total_hospitals, color: 'bg-green-500' },
    { label: 'Available Units', value: stats?.total_units_available, color: 'bg-red-500' },
    { label: 'Total Donations', value: stats?.total_donations, color: 'bg-purple-500' },
    { label: 'Total Requests', value: stats?.total_requests, color: 'bg-yellow-500' },
    { label: 'Pending Requests', value: stats?.pending_requests, color: 'bg-orange-500' },
    { label: 'Emergency Requests', value: stats?.emergency_requests, color: 'bg-pink-500' },
    { label: 'Upcoming Camps', value: stats?.upcoming_camps, color: 'bg-indigo-500' },
  ];

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">📊 Admin Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {cards.map((c) => (
          <div key={c.label} className={`${c.color} text-white rounded-xl p-5`}>
            <p className="text-sm opacity-90">{c.label}</p>
            <p className="text-3xl font-bold mt-1">{c.value ?? '-'}</p>
          </div>
        ))}
      </div>
      <div className="bg-white rounded-xl p-5 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Blood Group Distribution</h2>
        <div className="grid grid-cols-4 gap-2">
          {distribution.map((d: any) => (
            <div key={d.blood_group} className="text-center p-3 bg-gray-50 rounded-lg">
              <p className="font-bold text-red-600">{d.blood_group}</p>
              <p className="text-2xl font-bold">{d.count}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
