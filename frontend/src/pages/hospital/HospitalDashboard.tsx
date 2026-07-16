import React, { useEffect, useState } from 'react';
import { getDashboardStats, getBloodGroupDistribution } from '../../api/dashboard';
import { getRequests } from '../../api/requests';
import type { DashboardStats, BloodRequest } from '../../types';

const HospitalDashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [requests, setRequests] = useState<BloodRequest[]>([]);

  useEffect(() => {
    getDashboardStats().then((r) => setStats(r.data));
    getRequests().then((r) => setRequests(r.data.slice(0, 5)));
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">📊 Hospital Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white rounded-xl p-5 shadow-sm"><p className="text-sm text-gray-500">Available Units</p><p className="text-3xl font-bold text-red-600">{stats?.total_units_available || 0}</p></div>
        <div className="bg-white rounded-xl p-5 shadow-sm"><p className="text-sm text-gray-500">My Requests</p><p className="text-3xl font-bold text-blue-600">{stats?.total_requests || 0}</p></div>
        <div className="bg-white rounded-xl p-5 shadow-sm"><p className="text-sm text-gray-500">Pending</p><p className="text-3xl font-bold text-orange-600">{stats?.pending_requests || 0}</p></div>
        <div className="bg-white rounded-xl p-5 shadow-sm"><p className="text-sm text-gray-500">Upcoming Camps</p><p className="text-3xl font-bold text-green-600">{stats?.upcoming_camps || 0}</p></div>
      </div>
      <div className="bg-white rounded-xl p-5 shadow-sm">
        <h2 className="text-lg font-semibold mb-3">Recent Requests</h2>
        <table className="w-full text-sm">
          <thead className="text-gray-600">
            <tr><th className="p-2 text-left">ID</th><th className="p-2 text-left">Blood Group</th><th className="p-2 text-left">Quantity</th><th className="p-2 text-left">Urgency</th><th className="p-2 text-left">Status</th></tr>
          </thead>
          <tbody>
            {requests.map((r) => (
              <tr key={r.id} className="border-t">
                <td className="p-2">#{r.id}</td>
                <td className="p-2">{r.blood_group}</td>
                <td className="p-2">{r.quantity_ml}ml</td>
                <td className="p-2">{r.urgency}</td>
                <td className="p-2">{r.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default HospitalDashboard;
