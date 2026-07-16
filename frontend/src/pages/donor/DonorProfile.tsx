import React, { useEffect, useState } from 'react';
import { getDonor, updateDonor } from '../../api/donors';
import { useAuth } from '../../contexts/AuthContext';
import type { Donor } from '../../types';

const DonorProfile: React.FC = () => {
  const { user } = useAuth();
  const [donor, setDonor] = useState<Donor | null>(null);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState<any>({});

  const fetchDonor = async () => {
    const res = await getDonor(user!.id);
    setDonor(res.data);
    setForm(res.data);
  };

  useEffect(() => { fetchDonor(); }, []);

  const handleSave = async () => {
    await updateDonor(donor!.id, form);
    setEditing(false);
    fetchDonor();
  };

  if (!donor) return <div>Loading...</div>;

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">👤 My Profile</h1>
      <div className="bg-white rounded-xl p-6 shadow-sm space-y-4">
        {['first_name', 'last_name', 'phone', 'city', 'state', 'address'].map((f) => (
          <div key={f}>
            <label className="text-sm text-gray-500 capitalize">{f.replace('_', ' ')}</label>
            {editing ? (
              <input value={form[f] || ''} onChange={(e) => setForm({ ...form, [f]: e.target.value })}
                className="w-full px-3 py-2 border rounded-lg" />
            ) : (
              <p className="font-medium">{donor[f as keyof Donor] || '-'}</p>
            )}
          </div>
        ))}
        <div>
          <p className="text-sm text-gray-500">Blood Group</p>
          <p className="font-bold text-red-600 text-lg">{donor.blood_group}</p>
        </div>
        {editing ? (
          <div className="flex gap-2">
            <button onClick={handleSave} className="bg-red-600 text-white px-4 py-2 rounded-lg">Save</button>
            <button onClick={() => setEditing(false)} className="bg-gray-300 px-4 py-2 rounded-lg">Cancel</button>
          </div>
        ) : (
          <button onClick={() => setEditing(true)} className="bg-gray-800 text-white px-4 py-2 rounded-lg">Edit Profile</button>
        )}
      </div>
    </div>
  );
};

export default DonorProfile;
