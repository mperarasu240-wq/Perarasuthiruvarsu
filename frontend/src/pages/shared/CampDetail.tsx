import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { getCamp, registerForCamp } from '../../api/camps';
import type { BloodCamp } from '../../types';

const CampDetail: React.FC = () => {
  const { id } = useParams();
  const [camp, setCamp] = useState<BloodCamp | null>(null);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    if (id) getCamp(+id).then((r) => setCamp(r.data)).catch(() => {});
  }, [id]);

  const handleRegister = async () => {
    try {
      await registerForCamp(+id!);
      setMsg('Registered successfully!');
    } catch (err: any) {
      setMsg(err.response?.data?.detail || 'Registration failed');
    }
  };

  if (!camp) return <div className="text-center py-12">Loading...</div>;

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-xl p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-gray-800">{camp.name}</h1>
        <p className="text-gray-500 mt-2">{camp.description}</p>
        <div className="mt-4 space-y-2 text-sm">
          <p>📍 {camp.address}, {camp.city}, {camp.state} - {camp.pincode}</p>
          <p>📅 {camp.camp_date} | 🕒 {camp.start_time} - {camp.end_time}</p>
          <p>👤 Organizer: {camp.organizer || 'N/A'}</p>
          <p>📞 {camp.contact_phone || 'N/A'}</p>
          <p>👥 Max Capacity: {camp.max_capacity || 'Unlimited'}</p>
          <p>📌 Status: <span className="px-2 py-0.5 bg-green-100 text-green-700 rounded">{camp.status}</span></p>
        </div>
        {msg && <div className="mt-3 p-2 bg-green-50 text-green-700 rounded text-sm">{msg}</div>}
        <button onClick={handleRegister} className="mt-4 bg-red-600 text-white px-6 py-2 rounded-lg hover:bg-red-700 transition">Register for Camp</button>
      </div>
    </div>
  );
};

export default CampDetail;
