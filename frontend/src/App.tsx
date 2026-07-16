import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import AppLayout from './components/layout/AppLayout';
import LoginPage from './pages/auth/LoginPage';
import RegisterPage from './pages/auth/RegisterPage';
import AdminDashboard from './pages/admin/AdminDashboard';
import ManageDonors from './pages/admin/ManageDonors';
import ManageHospitals from './pages/admin/ManageHospitals';
import ManageInventory from './pages/admin/ManageInventory';
import ManageDonations from './pages/admin/ManageDonations';
import ManageRequests from './pages/admin/ManageRequests';
import ManageCamps from './pages/admin/ManageCamps';
import DonorDashboard from './pages/donor/DonorDashboard';
import DonorProfile from './pages/donor/DonorProfile';
import MyDonations from './pages/donor/MyDonations';
import EmergencyAlerts from './pages/donor/EmergencyAlerts';
import HospitalDashboard from './pages/hospital/HospitalDashboard';
import HospitalProfile from './pages/hospital/HospitalProfile';
import MyRequests from './pages/hospital/MyRequests';
import CreateEmergencyRequest from './pages/hospital/CreateEmergencyRequest';
import BloodCamps from './pages/shared/BloodCamps';
import CampDetail from './pages/shared/CampDetail';
import BloodInventory from './pages/shared/BloodInventory';
import NotFound from './pages/shared/NotFound';

type ProtectedRouteProps = { roles?: string[]; children?: React.ReactNode };

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ roles, children }) => {
  const { user, loading } = useAuth();
  if (loading) return <div className="flex items-center justify-center h-screen"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-red-600"></div></div>;
  if (!user) return <Navigate to="/login" />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/" />;
  return <>{children || <Outlet />}</>;
};

const App: React.FC = () => (
  <BrowserRouter>
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
          <Route path="/admin/dashboard" element={<ProtectedRoute roles={['admin']}><AdminDashboard /></ProtectedRoute>} />
          <Route path="/admin/donors" element={<ProtectedRoute roles={['admin']}><ManageDonors /></ProtectedRoute>} />
          <Route path="/admin/hospitals" element={<ProtectedRoute roles={['admin']}><ManageHospitals /></ProtectedRoute>} />
          <Route path="/admin/inventory" element={<ProtectedRoute roles={['admin']}><ManageInventory /></ProtectedRoute>} />
          <Route path="/admin/donations" element={<ProtectedRoute roles={['admin']}><ManageDonations /></ProtectedRoute>} />
          <Route path="/admin/requests" element={<ProtectedRoute roles={['admin']}><ManageRequests /></ProtectedRoute>} />
          <Route path="/admin/camps" element={<ProtectedRoute roles={['admin']}><ManageCamps /></ProtectedRoute>} />
          <Route path="/donor/dashboard" element={<ProtectedRoute roles={['donor']}><DonorDashboard /></ProtectedRoute>} />
          <Route path="/donor/profile" element={<ProtectedRoute roles={['donor']}><DonorProfile /></ProtectedRoute>} />
          <Route path="/donor/donations" element={<ProtectedRoute roles={['donor']}><MyDonations /></ProtectedRoute>} />
          <Route path="/donor/emergency-alerts" element={<ProtectedRoute roles={['donor']}><EmergencyAlerts /></ProtectedRoute>} />
          <Route path="/hospital/dashboard" element={<ProtectedRoute roles={['hospital']}><HospitalDashboard /></ProtectedRoute>} />
          <Route path="/hospital/profile" element={<ProtectedRoute roles={['hospital']}><HospitalProfile /></ProtectedRoute>} />
          <Route path="/hospital/requests" element={<ProtectedRoute roles={['hospital']}><MyRequests /></ProtectedRoute>} />
          <Route path="/hospital/emergency-request" element={<ProtectedRoute roles={['hospital']}><CreateEmergencyRequest /></ProtectedRoute>} />
          <Route path="/camps" element={<BloodCamps />} />
          <Route path="/camps/:id" element={<CampDetail />} />
          <Route path="/inventory" element={<BloodInventory />} />
        </Route>
        <Route path="/" element={<Navigate to="/login" />} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </AuthProvider>
  </BrowserRouter>
);

export default App;
