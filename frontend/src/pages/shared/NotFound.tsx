import React from 'react';
import { Link } from 'react-router-dom';

const NotFound: React.FC = () => (
  <div className="min-h-screen flex items-center justify-center bg-gray-100">
    <div className="text-center">
      <h1 className="text-6xl font-bold text-red-600">404</h1>
      <p className="text-xl text-gray-600 mt-2">Page not found</p>
      <Link to="/login" className="inline-block mt-4 text-red-600 hover:underline">Go to Login</Link>
    </div>
  </div>
);

export default NotFound;
