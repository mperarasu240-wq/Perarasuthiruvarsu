import React, { useEffect, useState } from 'react';
import { getCamps } from '../../api/camps';
import type { BloodCamp } from '../../types';

const ManageCamps: React.FC = () => {
  const [camps, setCamps] = useState<BloodCamp[]>([]);

  useEffect(() => {
    getCamps().then((r) => setCamps(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">🏕️ Manage Camps</h1>
      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">Name</th>
              <th className="p-3 text-left">Location</th>
              <th className="p-3 text-left">Date</th>
              <th className="p-3 text-left">Time</th>
              <th className="p-3 text-left">Status</th>
              <th className="p-3 text-left">Capacity</th>
            </tr>
          </thead>
          <tbody>
            {camps.map((c) => (
              <tr key={c.id} className="border-t hover:bg-gray-50">
                <td className="p-3 font-medium">{c.name}</td>
                <td className="p-3">{c.city}, {c.state}</td>
                <td className="p-3">{c.camp_date}</td>
                <td className="p-3">{c.start_time} - {c.end_time}</td>
                <td className="p-3"><span className={`px-2 py-0.5 rounded text-xs font-medium ${c.status === 'upcoming' ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-700'}`}>{c.status}</span></td>
                <td className="p-3">{c.max_capacity || 'Unlimited'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ManageCamps;
