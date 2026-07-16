import React, { useEffect, useState } from 'react';
import { getDonors } from '../../api/donors';
import type { Donor } from '../../types';

const ManageDonors: React.FC = () => {
  const [donors, setDonors] = useState<Donor[]>([]);

  useEffect(() => {
    getDonors().then((r) => setDonors(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">👥 Manage Donors</h1>
      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">Name</th>
              <th className="p-3 text-left">Blood Group</th>
              <th className="p-3 text-left">Phone</th>
              <th className="p-3 text-left">City</th>
              <th className="p-3 text-left">Available</th>
              <th className="p-3 text-left">Last Donation</th>
            </tr>
          </thead>
          <tbody>
            {donors.map((d) => (
              <tr key={d.id} className="border-t hover:bg-gray-50">
                <td className="p-3">{d.first_name} {d.last_name}</td>
                <td className="p-3"><span className="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-bold">{d.blood_group}</span></td>
                <td className="p-3">{d.phone}</td>
                <td className="p-3">{d.city}</td>
                <td className="p-3">{d.is_available ? '✅' : '❌'}</td>
                <td className="p-3">{d.last_donation_date || 'Never'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ManageDonors;
