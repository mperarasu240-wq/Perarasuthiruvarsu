import React, { useEffect, useState } from 'react';
import { getHospitals } from '../../api/hospitals';
import type { Hospital } from '../../types';

const ManageHospitals: React.FC = () => {
  const [hospitals, setHospitals] = useState<Hospital[]>([]);

  useEffect(() => {
    getHospitals().then((r) => setHospitals(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">🏥 Manage Hospitals</h1>
      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">Name</th>
              <th className="p-3 text-left">Phone</th>
              <th className="p-3 text-left">City</th>
              <th className="p-3 text-left">State</th>
              <th className="p-3 text-left">License</th>
            </tr>
          </thead>
          <tbody>
            {hospitals.map((h) => (
              <tr key={h.id} className="border-t hover:bg-gray-50">
                <td className="p-3 font-medium">{h.name}</td>
                <td className="p-3">{h.phone}</td>
                <td className="p-3">{h.city}</td>
                <td className="p-3">{h.state}</td>
                <td className="p-3">{h.license_number || 'N/A'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ManageHospitals;
