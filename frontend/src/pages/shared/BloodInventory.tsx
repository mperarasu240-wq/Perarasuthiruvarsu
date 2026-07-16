import React, { useEffect, useState } from 'react';
import { getInventorySummary } from '../../api/inventory';

const BloodInventory: React.FC = () => {
  const [summary, setSummary] = useState<any[]>([]);

  useEffect(() => {
    getInventorySummary().then((r) => setSummary(r.data)).catch(() => {});
  }, []);

  const bloodGroups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'];

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">📦 Blood Inventory</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {bloodGroups.map((bg) => {
          const item = summary.find((s: any) => s.blood_group === bg);
          return (
            <div key={bg} className={`bg-white rounded-xl p-4 shadow-sm border-l-4 ${item ? 'border-green-500' : 'border-gray-300'}`}>
              <p className="text-lg font-bold text-gray-800">{bg}</p>
              <p className="text-2xl font-bold text-red-600">{item?.count || 0}</p>
              <p className="text-xs text-gray-500">units available</p>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default BloodInventory;
