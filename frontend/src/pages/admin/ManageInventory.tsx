import React, { useEffect, useState } from 'react';
import { getInventory } from '../../api/inventory';
import type { BloodInventory } from '../../types';

const ManageInventory: React.FC = () => {
  const [items, setItems] = useState<BloodInventory[]>([]);

  useEffect(() => {
    getInventory().then((r) => setItems(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">📦 Manage Inventory</h1>
      <div className="bg-white rounded-xl shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">Blood Group</th>
              <th className="p-3 text-left">Quantity (ml)</th>
              <th className="p-3 text-left">Status</th>
              <th className="p-3 text-left">Expiry Date</th>
            </tr>
          </thead>
          <tbody>
            {items.map((i) => (
              <tr key={i.id} className="border-t hover:bg-gray-50">
                <td className="p-3"><span className="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-bold">{i.blood_group}</span></td>
                <td className="p-3">{i.quantity_ml}</td>
                <td className="p-3">{i.status}</td>
                <td className="p-3">{i.expiry_date}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ManageInventory;
