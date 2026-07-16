import React, { useEffect, useState } from 'react';
import { getDonations } from '../../api/donations';
import type { Donation } from '../../types';

const ManageDonations: React.FC = () => {
  const [donations, setDonations] = useState<Donation[]>([]);

  useEffect(() => {
    getDonations().then((r) => setDonations(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">💉 Manage Donations</h1>
      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">ID</th>
              <th className="p-3 text-left">Donor ID</th>
              <th className="p-3 text-left">Blood Group</th>
              <th className="p-3 text-left">Quantity</th>
              <th className="p-3 text-left">Status</th>
              <th className="p-3 text-left">Date</th>
            </tr>
          </thead>
          <tbody>
            {donations.map((d) => (
              <tr key={d.id} className="border-t hover:bg-gray-50">
                <td className="p-3">#{d.id}</td>
                <td className="p-3">{d.donor_id}</td>
                <td className="p-3"><span className="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-bold">{d.blood_group}</span></td>
                <td className="p-3">{d.quantity_ml}ml</td>
                <td className="p-3"><span className={`px-2 py-0.5 rounded text-xs font-medium ${d.status === 'completed' ? 'bg-green-100 text-green-700' : d.status === 'on_the_way' ? 'bg-yellow-100 text-yellow-700' : 'bg-gray-100 text-gray-700'}`}>{d.status}</span></td>
                <td className="p-3">{d.donation_date || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ManageDonations;
