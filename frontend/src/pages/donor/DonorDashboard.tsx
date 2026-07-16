import React, { useEffect, useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { getDonorDonations, getDonorEligibility } from '../../api/donors';
import { getDonorAlerts } from '../../api/alerts';
import type { Donation } from '../../types';

const DonorDashboard: React.FC = () => {
  const { user } = useAuth();
  const [donations, setDonations] = useState<Donation[]>([]);
  const [eligibility, setEligibility] = useState<any>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [donorId, setDonorId] = useState<number | null>(null);

  useEffect(() => {
    if (user?.role === 'donor') {
      getDonorDonations(user.id).then((r) => { setDonations(r.data.slice(0, 5)); setDonorId(r.data[0]?.donor_id || user.id); });
    }
  }, [user]);

  useEffect(() => {
    if (donorId) {
      getDonorEligibility(donorId).then((r) => setEligibility(r.data));
      getDonorAlerts(donorId).then((r) => setAlerts(r.data));
    }
  }, [donorId]);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">🩸 Donor Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-white rounded-xl p-5 shadow-sm">
          <p className="text-sm text-gray-500">Eligibility</p>
          <p className={`text-2xl font-bold ${eligibility?.eligible ? 'text-green-600' : 'text-red-600'}`}>
            {eligibility?.eligible ? '✅ Eligible' : '❌ Not Eligible'}
          </p>
          <p className="text-xs text-gray-400 mt-1">{eligibility?.message}</p>
        </div>
        <div className="bg-white rounded-xl p-5 shadow-sm">
          <p className="text-sm text-gray-500">Total Donations</p>
          <p className="text-3xl font-bold text-red-600">{donations.length}</p>
        </div>
        <div className="bg-white rounded-xl p-5 shadow-sm">
          <p className="text-sm text-gray-500">Emergency Alerts</p>
          <p className="text-3xl font-bold text-orange-600">{alerts.length}</p>
        </div>
      </div>
      <div className="bg-white rounded-xl p-5 shadow-sm">
        <h2 className="text-lg font-semibold mb-3">Recent Donations</h2>
        <table className="w-full text-sm">
          <thead className="text-gray-600">
            <tr><th className="p-2 text-left">Date</th><th className="p-2 text-left">Blood Group</th><th className="p-2 text-left">Quantity</th><th className="p-2 text-left">Status</th></tr>
          </thead>
          <tbody>
            {donations.map((d) => (
              <tr key={d.id} className="border-t">
                <td className="p-2">{d.donation_date || '-'}</td>
                <td className="p-2">{d.blood_group}</td>
                <td className="p-2">{d.quantity_ml}ml</td>
                <td className="p-2">{d.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default DonorDashboard;
