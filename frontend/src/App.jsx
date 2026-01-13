import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Navbar, Sidebar, ProtectedRoute } from './components/common';
import {
  PatientDashboard,
  ConsultantDashboard,
  AdminDashboard,
  LoginPage,
  SignupPage,
  UnauthorizedPage,
} from './pages';
import { AuthProvider } from './context/AuthContext';

export const AppRoutes = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [onTabChange, setOnTabChange] = useState(null);

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const handleSidebarTabChange = (tabCallback) => {
    setOnTabChange(() => tabCallback);
  };

  return (
    <Router>
      <Routes>
        {/* Auth Routes */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/unauthorized" element={<UnauthorizedPage />} />

        {/* Protected Routes */}
        <Route
          path="/*"
          element={
            <>
              <Navbar toggleSidebar={toggleSidebar} />
              <div className="flex">
                <Sidebar isOpen={sidebarOpen} toggleSidebar={toggleSidebar} onTabChange={onTabChange} />
                <main className="flex-1 p-6 overflow-auto">
                  <Routes>
                    {/* Patient Routes */}
                    <Route
                      path="/patient/dashboard"
                      element={
                        <ProtectedRoute requiredRole="patient">
                          <PatientDashboard onTabChange={handleSidebarTabChange} />
                        </ProtectedRoute>
                      }
                    />
                    <Route
                      path="/patient/*"
                      element={
                        <ProtectedRoute requiredRole="patient">
                          <PatientDashboard onTabChange={handleSidebarTabChange} />
                        </ProtectedRoute>
                      }
                    />

                    {/* Consultant Routes */}
                    <Route
                      path="/consultant/dashboard"
                      element={
                        <ProtectedRoute requiredRole="consultant">
                          <ConsultantDashboard onTabChange={handleSidebarTabChange} />
                        </ProtectedRoute>
                      }
                    />
                    <Route
                      path="/consultant/*"
                      element={
                        <ProtectedRoute requiredRole="consultant">
                          <ConsultantDashboard onTabChange={handleSidebarTabChange} />
                        </ProtectedRoute>
                      }
                    />

                    {/* Admin Routes */}
                    <Route
                      path="/admin/dashboard"
                      element={
                        <ProtectedRoute requiredRole="admin">
                          <AdminDashboard />
                        </ProtectedRoute>
                      }
                    />
                    <Route
                      path="/admin/*"
                      element={
                        <ProtectedRoute requiredRole="admin">
                          <AdminDashboard />
                        </ProtectedRoute>
                      }
                    />

                    {/* Fallback */}
                    <Route path="/" element={<Navigate to="/login" replace />} />
                    <Route path="*" element={<Navigate to="/" replace />} />
                  </Routes>
                </main>
              </div>
            </>
          }
        />
      </Routes>
    </Router>
  );
};

function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  );
}

export default App
