import React, { useEffect, useState } from 'react';
import { getHospital, updateHospital } from '../../api/hospitals';
import { useAuth } from '../../contexts/AuthContext';
import type { Hospital } from '../../types';

const HospitalProfile: React.FC = () => {
  const { user } = useAuth();
  const [hospital, setHospital] = useState<Hospital | null>(null);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState<any>({});

  const fetch = async () => {
    const res = await getHospital(user!.id);
    setHospital(res.data);
    setForm(res.data);
  };

  useEffect(() => { fetch(); }, []);

  const handleSave = async () => {
    await updateHospital(hospital!.id, form);
    setEditing(false);
    fetch();
  };

  if (!hospital) return <div>Loading...</div>;

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">🏥 Hospital Profile</h1>
      <div className="bg-white rounded-xl p-6 shadow-sm space-y-4">
        {['name', 'phone', 'city', 'state', 'address', 'contact_person', 'license_number'].map((f) => (
          <div key={f}>
            <label className="text-sm text-gray-500 capitalize">{f.replace('_', ' ')}</label>
            {editing ? (
              <input value={form[f] || ''} onChange={(e) => setForm({ ...form, [f]: e.target.value })}
                className="w-full px-3 py-2 border rounded-lg" />
            ) : (
              <p className="font-medium">{hospital[f as keyof Hospital] || '-'}</p>
            )}
          </div>
        ))}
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

export default HospitalProfile;
