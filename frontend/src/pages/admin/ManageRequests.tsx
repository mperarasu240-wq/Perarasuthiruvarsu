import React, { useEffect, useState } from 'react';
import { getRequests, updateRequestStatus } from '../../api/requests';
import type { BloodRequest } from '../../types';

const ManageRequests: React.FC = () => {
  const [requests, setRequests] = useState<BloodRequest[]>([]);

  const fetch = () => getRequests().then((r) => setRequests(r.data));

  useEffect(() => { fetch(); }, []);

  const handleStatus = async (id: number, status: string) => {
    await updateRequestStatus(id, status);
    fetch();
  };

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">📋 Manage Requests</h1>
      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">ID</th>
              <th className="p-3 text-left">Hospital</th>
              <th className="p-3 text-left">Blood Group</th>
              <th className="p-3 text-left">Qty</th>
              <th className="p-3 text-left">Urgency</th>
              <th className="p-3 text-left">Emergency</th>
              <th className="p-3 text-left">Status</th>
              <th className="p-3 text-left">Action</th>
            </tr>
          </thead>
          <tbody>
            {requests.map((r) => (
              <tr key={r.id} className="border-t hover:bg-gray-50">
                <td className="p-3">#{r.id}</td>
                <td className="p-3">{r.hospital_id}</td>
                <td className="p-3"><span className="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-bold">{r.blood_group}</span></td>
                <td className="p-3">{r.quantity_ml}ml</td>
                <td className="p-3">{r.urgency}</td>
                <td className="p-3">{r.is_emergency ? '🚨' : '-'}</td>
                <td className="p-3">{r.status}</td>
                <td className="p-3">
                  {r.status === 'pending' && (
                    <button onClick={() => handleStatus(r.id, 'approved')} className="text-xs bg-green-600 text-white px-2 py-1 rounded mr-1">Approve</button>
                  )}
                  {r.status === 'approved' && (
                    <button onClick={() => handleStatus(r.id, 'fulfilled')} className="text-xs bg-blue-600 text-white px-2 py-1 rounded mr-1">Fulfill</button>
                  )}
                  {r.status === 'pending' && (
                    <button onClick={() => handleStatus(r.id, 'rejected')} className="text-xs bg-gray-600 text-white px-2 py-1 rounded">Reject</button>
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

export default ManageRequests;
