import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const Sidebar: React.FC = () => {
  const { user } = useAuth();

  const adminLinks = [
    { to: '/admin/dashboard', label: 'Dashboard', icon: '📊' },
    { to: '/admin/donors', label: 'Donors', icon: '🩸' },
    { to: '/admin/hospitals', label: 'Hospitals', icon: '🏥' },
    { to: '/admin/inventory', label: 'Inventory', icon: '📦' },
    { to: '/admin/donations', label: 'Donations', icon: '💉' },
    { to: '/admin/requests', label: 'Requests', icon: '📋' },
    { to: '/admin/camps', label: 'Camps', icon: '🏕️' },
  ];

  const donorLinks = [
    { to: '/donor/dashboard', label: 'Dashboard', icon: '📊' },
    { to: '/donor/profile', label: 'Profile', icon: '👤' },
    { to: '/donor/donations', label: 'My Donations', icon: '💉' },
    { to: '/donor/emergency-alerts', label: 'Emergency Alerts', icon: '🚨' },
  ];

  const hospitalLinks = [
    { to: '/hospital/dashboard', label: 'Dashboard', icon: '📊' },
    { to: '/hospital/profile', label: 'Profile', icon: '🏥' },
    { to: '/hospital/requests', label: 'My Requests', icon: '📋' },
    { to: '/hospital/emergency-request', label: 'Emergency Request', icon: '🚨' },
  ];

  const sharedLinks = [
    { to: '/camps', label: 'Blood Camps', icon: '🏕️' },
    { to: '/inventory', label: 'Blood Inventory', icon: '📦' },
  ];

  const links =
    user?.role === 'admin' ? adminLinks :
    user?.role === 'donor' ? donorLinks :
    hospitalLinks;

  const allLinks = [...links, ...sharedLinks];

  return (
    <aside className="w-64 bg-gray-900 text-white min-h-screen flex flex-col">
      <div className="p-5 text-xl font-bold text-red-500 border-b border-gray-700">🩸 BloodLink</div>
      <nav className="flex-1 p-3 space-y-1">
        {allLinks.map((l) => (
          <NavLink
            key={l.to}
            to={l.to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm transition ${
                isActive ? 'bg-red-600 text-white' : 'text-gray-300 hover:bg-gray-800'
              }`
            }
          >
            <span>{l.icon}</span> {l.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
};

export default Sidebar;
