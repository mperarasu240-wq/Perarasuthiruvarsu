import React, { useState } from 'react';
import { createRequest, markEmergency } from '../../api/requests';

const CreateEmergencyRequest: React.FC = () => {
  const [form, setForm] = useState({
    blood_group: 'O+', quantity_ml: 450, urgency: 'critical',
    patient_name: '', patient_age: 0, diagnosis: '', notes: ''
  });
  const [msg, setMsg] = useState('');
  const [requestId, setRequestId] = useState<number | null>(null);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await createRequest({ ...form, is_emergency: true } as any);
      setRequestId(res.data.id);
      await markEmergency(res.data.id);
      setMsg(`Emergency request #${res.data.id} created! AI matching and alerts triggered.`);
    } catch (err: any) {
      setMsg(err.response?.data?.detail || 'Failed to create request');
    }
  };

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">🚨 Create Emergency Blood Request</h1>
      {msg && <div className="bg-green-50 text-green-700 p-4 rounded-lg mb-4">{msg}</div>}
      <form onSubmit={handleCreate} className="bg-white rounded-xl p-6 shadow-sm space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <select value={form.blood_group} onChange={(e) => setForm({ ...form, blood_group: e.target.value })} className="border rounded-lg px-3 py-2">
            {['A+','A-','B+','B-','AB+','AB-','O+','O-'].map(g => <option key={g}>{g}</option>)}
          </select>
          <input type="number" placeholder="Quantity (ml)" value={form.quantity_ml} onChange={(e) => setForm({ ...form, quantity_ml: +e.target.value })} className="border rounded-lg px-3 py-2" />
        </div>
        <input placeholder="Patient Name" value={form.patient_name} onChange={(e) => setForm({ ...form, patient_name: e.target.value })} className="border rounded-lg px-3 py-2 w-full" />
        <div className="grid grid-cols-2 gap-4">
          <input type="number" placeholder="Patient Age" value={form.patient_age || ''} onChange={(e) => setForm({ ...form, patient_age: +e.target.value })} className="border rounded-lg px-3 py-2" />
          <input placeholder="Diagnosis" value={form.diagnosis} onChange={(e) => setForm({ ...form, diagnosis: e.target.value })} className="border rounded-lg px-3 py-2" />
        </div>
        <textarea placeholder="Additional Notes" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} className="border rounded-lg px-3 py-2 w-full" rows={3} />
        <button type="submit" className="w-full bg-red-600 text-white py-3 rounded-lg font-semibold hover:bg-red-700 text-lg">
          🚨 Create Emergency Request & Trigger AI Match
        </button>
      </form>
    </div>
  );
};

export default CreateEmergencyRequest;
