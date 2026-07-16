import React, { useEffect, useState } from 'react';
import { getDonorAlerts } from '../../api/alerts';
import { acceptAlert, declineAlert } from '../../api/responses';
import { useAuth } from '../../contexts/AuthContext';
import type { EmergencyAlert } from '../../types';

const EmergencyAlerts: React.FC = () => {
  const { user } = useAuth();
  const [alerts, setAlerts] = useState<EmergencyAlert[]>([]);

  const fetch = () => {
    if (user?.id) getDonorAlerts(user.id).then((r) => setAlerts(r.data));
  };

  useEffect(() => { fetch(); }, [user]);

  const handleAccept = async (alertId: number) => {
    await acceptAlert(alertId, 30);
    fetch();
  };

  const handleDecline = async (alertId: number) => {
    await declineAlert(alertId);
    fetch();
  };

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">🚨 Emergency Alerts</h1>
      {alerts.length === 0 && <p className="text-gray-500 text-center py-12">No emergency alerts.</p>}
      <div className="space-y-4">
        {alerts.map((a) => (
          <div key={a.id} className="bg-white rounded-xl p-5 shadow-sm border-l-4 border-red-500">
            <p className="font-semibold text-gray-800">{a.message || 'Emergency blood request near you!'}</p>
            <p className="text-xs text-gray-500 mt-1">Sent: {new Date(a.sent_at).toLocaleString()}</p>
            <div className="flex gap-2 mt-3">
              <button onClick={() => handleAccept(a.id)} className="bg-green-600 text-white px-4 py-1.5 rounded text-sm hover:bg-green-700">Accept</button>
              <button onClick={() => handleDecline(a.id)} className="bg-gray-400 text-white px-4 py-1.5 rounded text-sm hover:bg-gray-500">Decline</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default EmergencyAlerts;
