import React, { useEffect, useState } from 'react';
import { getRequests, createRequest } from '../../api/requests';
import type { BloodRequest } from '../../types';

const MyRequests: React.FC = () => {
  const [requests, setRequests] = useState<BloodRequest[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ blood_group: 'O+', quantity_ml: 450, urgency: 'medium', patient_name: '', patient_age: 0, notes: '' });

  const fetch = () => getRequests().then((r) => setRequests(r.data));

  useEffect(() => { fetch(); }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await createRequest(form as any);
    setShowForm(false);
    fetch();
  };

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-800">📋 My Requests</h1>
        <button onClick={() => setShowForm(!showForm)} className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700">
          {showForm ? 'Cancel' : '+ New Request'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="bg-white rounded-xl p-5 shadow-sm mb-6 grid grid-cols-2 gap-4">
          <select value={form.blood_group} onChange={(e) => setForm({ ...form, blood_group: e.target.value })} className="border rounded-lg px-3 py-2">
            {['A+','A-','B+','B-','AB+','AB-','O+','O-'].map(g => <option key={g}>{g}</option>)}
          </select>
          <input type="number" placeholder="Quantity (ml)" value={form.quantity_ml} onChange={(e) => setForm({ ...form, quantity_ml: +e.target.value })} className="border rounded-lg px-3 py-2" />
          <select value={form.urgency} onChange={(e) => setForm({ ...form, urgency: e.target.value })} className="border rounded-lg px-3 py-2">
            <option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="critical">Critical</option>
          </select>
          <input placeholder="Patient Name" value={form.patient_name} onChange={(e) => setForm({ ...form, patient_name: e.target.value })} className="border rounded-lg px-3 py-2" />
          <input type="number" placeholder="Patient Age" value={form.patient_age || ''} onChange={(e) => setForm({ ...form, patient_age: +e.target.value })} className="border rounded-lg px-3 py-2" />
          <textarea placeholder="Notes" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} className="border rounded-lg px-3 py-2 col-span-2" />
          <button type="submit" className="col-span-2 bg-red-600 text-white py-2 rounded-lg hover:bg-red-700">Submit Request</button>
        </form>
      )}

      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr><th className="p-3 text-left">ID</th><th className="p-3 text-left">Blood</th><th className="p-3 text-left">Qty</th><th className="p-3 text-left">Urgency</th><th className="p-3 text-left">Emergency</th><th className="p-3 text-left">Status</th><th className="p-3 text-left">Date</th></tr>
          </thead>
          <tbody>
            {requests.map((r) => (
              <tr key={r.id} className="border-t hover:bg-gray-50">
                <td className="p-3">#{r.id}</td>
                <td className="p-3"><span className="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-bold">{r.blood_group}</span></td>
                <td className="p-3">{r.quantity_ml}ml</td>
                <td className="p-3">{r.urgency}</td>
                <td className="p-3">{r.is_emergency ? '🚨' : '-'}</td>
                <td className="p-3">{r.status}</td>
                <td className="p-3">{r.requested_date || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default MyRequests;
