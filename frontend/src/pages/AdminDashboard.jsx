import React, { useState, useContext, useEffect } from 'react';
import { Card, CardHeader, CardTitle, Alert, LoadingSpinner } from '../components/common';
import { adminAPI } from '../api/client';
import { AuthContext } from '../context/AuthContext';
import { ArrowUp, ArrowDown, Trash2 } from 'lucide-react';

export const AdminDashboard = () => {
  const { user } = useContext(AuthContext);
  const [allUsers, setAllUsers] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionLoading, setActionLoading] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [usersRes, statsRes] = await Promise.all([
        adminAPI.getAllUsers(),
        adminAPI.getSystemStats(),
      ]);
      setAllUsers(usersRes.data);
      setStats(statsRes.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch data');
    } finally {
      setLoading(false);
    }
  };

  const handlePromoteConsultant = async (userId) => {
    setActionLoading(userId);
    try {
      await adminAPI.promoteToConsultant(userId);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to promote user');
    } finally {
      setActionLoading(null);
    }
  };

  const handlePromoteAdmin = async (userId) => {
    setActionLoading(userId);
    try {
      await adminAPI.promoteToAdmin(userId);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to promote user');
    } finally {
      setActionLoading(null);
    }
  };

  const handleDemote = async (userId) => {
    setActionLoading(userId);
    try {
      await adminAPI.demoteToPatient(userId);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to demote user');
    } finally {
      setActionLoading(null);
    }
  };

  if (loading) return <LoadingSpinner fullScreen />;

  return (
    <div className="space-y-6">
      {/* Header */}
      <Card>
        <h1 className="text-3xl font-bold text-gray-800 mb-2">
          Admin Dashboard
        </h1>
        <p className="text-gray-600">System Management & User Control</p>
      </Card>

      {error && <Alert type="error" message={error} />}

      {/* Statistics */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card>
            <div className="text-center">
              <p className="text-4xl font-bold text-blue-600">{stats.total_users}</p>
              <p className="text-gray-600 text-sm">Total Users</p>
            </div>
          </Card>
          <Card>
            <div className="text-center">
              <p className="text-4xl font-bold text-green-600">{stats.total_patients}</p>
              <p className="text-gray-600 text-sm">Patients</p>
            </div>
          </Card>
          <Card>
            <div className="text-center">
              <p className="text-4xl font-bold text-purple-600">{stats.total_consultants}</p>
              <p className="text-gray-600 text-sm">Consultants</p>
            </div>
          </Card>
          <Card>
            <div className="text-center">
              <p className="text-4xl font-bold text-orange-600">{stats.active_connections}</p>
              <p className="text-gray-600 text-sm">Active Connections</p>
            </div>
          </Card>
        </div>
      )}

      {/* Users Table */}
      {allUsers && (
        <>
          {/* Patients */}
          {allUsers.patients?.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Patients ({allUsers.patients.length})</CardTitle>
              </CardHeader>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50 border-b">
                    <tr>
                      <th className="px-4 py-2 text-left">Username</th>
                      <th className="px-4 py-2 text-left">Email</th>
                      <th className="px-4 py-2 text-center">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {allUsers.patients.map((user) => (
                      <tr key={user.id} className="border-b hover:bg-gray-50">
                        <td className="px-4 py-2 font-semibold">{user.username}</td>
                        <td className="px-4 py-2">{user.email}</td>
                        <td className="px-4 py-2 text-center flex gap-2 justify-center">
                          <button
                            onClick={() => handlePromoteConsultant(user.id)}
                            disabled={actionLoading === user.id}
                            className="btn-primary px-3 py-1 text-sm flex items-center gap-1 disabled:opacity-50"
                          >
                            <ArrowUp size={14} />
                            Consultant
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          )}

          {/* Consultants */}
          {allUsers.consultants?.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Consultants ({allUsers.consultants.length})</CardTitle>
              </CardHeader>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50 border-b">
                    <tr>
                      <th className="px-4 py-2 text-left">Username</th>
                      <th className="px-4 py-2 text-left">Email</th>
                      <th className="px-4 py-2 text-center">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {allUsers.consultants.map((user) => (
                      <tr key={user.id} className="border-b hover:bg-gray-50">
                        <td className="px-4 py-2 font-semibold">{user.username}</td>
                        <td className="px-4 py-2">{user.email}</td>
                        <td className="px-4 py-2 text-center flex gap-2 justify-center">
                          <button
                            onClick={() => handlePromoteAdmin(user.id)}
                            disabled={actionLoading === user.id}
                            className="btn-primary px-3 py-1 text-sm flex items-center gap-1 disabled:opacity-50"
                          >
                            <ArrowUp size={14} />
                            Admin
                          </button>
                          <button
                            onClick={() => handleDemote(user.id)}
                            disabled={actionLoading === user.id}
                            className="btn-secondary px-3 py-1 text-sm flex items-center gap-1 disabled:opacity-50"
                          >
                            <ArrowDown size={14} />
                            Patient
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          )}

          {/* Admins */}
          {allUsers.admins?.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Admins ({allUsers.admins.length})</CardTitle>
              </CardHeader>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50 border-b">
                    <tr>
                      <th className="px-4 py-2 text-left">Username</th>
                      <th className="px-4 py-2 text-left">Email</th>
                    </tr>
                  </thead>
                  <tbody>
                    {allUsers.admins.map((user) => (
                      <tr key={user.id} className="border-b hover:bg-gray-50">
                        <td className="px-4 py-2 font-semibold">{user.username}</td>
                        <td className="px-4 py-2">{user.email}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          )}
        </>
      )}
    </div>
  );
};
