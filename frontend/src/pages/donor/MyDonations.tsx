import React, { useEffect, useState } from 'react';
import { getDonationHistory, updateDonationStatus } from '../../api/donations';
import type { Donation } from '../../types';

const MyDonations: React.FC = () => {
  const [donations, setDonations] = useState<Donation[]>([]);

  const fetch = () => getDonationHistory().then((r) => setDonations(r.data));

  useEffect(() => { fetch(); }, []);

  const handleOnTheWay = async (id: number) => {
    await updateDonationStatus(id, 'on_the_way');
    fetch();
  };

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">💉 My Donations</h1>
      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">ID</th>
              <th className="p-3 text-left">Blood Group</th>
              <th className="p-3 text-left">Quantity</th>
              <th className="p-3 text-left">Date</th>
              <th className="p-3 text-left">Status</th>
              <th className="p-3 text-left">Action</th>
            </tr>
          </thead>
          <tbody>
            {donations.map((d) => (
              <tr key={d.id} className="border-t hover:bg-gray-50">
                <td className="p-3">#{d.id}</td>
                <td className="p-3"><span className="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-bold">{d.blood_group}</span></td>
                <td className="p-3">{d.quantity_ml}ml</td>
                <td className="p-3">{d.donation_date || '-'}</td>
                <td className="p-3"><span className={`px-2 py-0.5 rounded text-xs font-medium ${d.status === 'completed' ? 'bg-green-100 text-green-700' : d.status === 'on_the_way' ? 'bg-yellow-100 text-yellow-700' : 'bg-gray-100 text-gray-700'}`}>{d.status}</span></td>
                <td className="p-3">
                  {d.status === 'pending' && (
                    <button onClick={() => handleOnTheWay(d.id)} className="text-xs bg-yellow-500 text-white px-2 py-1 rounded">On The Way</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default MyDonations;
