import React from 'react';
import { useAuth } from '../../contexts/AuthContext';

const Navbar: React.FC = () => {
  const { user, logout } = useAuth();
  return (
    <header className="bg-white shadow-sm px-6 py-3 flex items-center justify-between">
      <h2 className="text-lg font-semibold text-gray-700">Blood Donor Management</h2>
      <div className="flex items-center gap-4">
        <span className="text-sm text-gray-500">{user?.email} <span className="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs">{user?.role}</span></span>
        <button onClick={logout} className="text-sm bg-red-600 text-white px-4 py-1.5 rounded hover:bg-red-700">Logout</button>
      </div>
    </header>
  );
};

export default Navbar;
