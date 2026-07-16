import React, { useEffect, useState } from 'react';
import { getUpcomingCamps } from '../../api/camps';
import type { BloodCamp } from '../../types';
import { Link } from 'react-router-dom';

const BloodCamps: React.FC = () => {
  const [camps, setCamps] = useState<BloodCamp[]>([]);

  useEffect(() => {
    getUpcomingCamps().then((r) => setCamps(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">🏕️ Upcoming Blood Donation Camps</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {camps.map((c) => (
          <div key={c.id} className="bg-white rounded-xl p-5 shadow-sm hover:shadow-md transition border border-gray-100">
            <h3 className="text-lg font-semibold text-gray-800">{c.name}</h3>
            <p className="text-sm text-gray-500 mt-1">{c.description}</p>
            <div className="mt-3 space-y-1 text-sm text-gray-600">
              <p>📍 {c.address}, {c.city}, {c.state}</p>
              <p>📅 {c.camp_date} | 🕒 {c.start_time} - {c.end_time}</p>
              {c.organizer && <p>👤 {c.organizer}</p>}
            </div>
            <Link to={`/camps/${c.id}`} className="inline-block mt-3 text-red-600 text-sm font-medium hover:underline">View Details →</Link>
          </div>
        ))}
      </div>
      {camps.length === 0 && <p className="text-gray-500 text-center py-12">No upcoming camps found.</p>}
    </div>
  );
};

export default BloodCamps;
