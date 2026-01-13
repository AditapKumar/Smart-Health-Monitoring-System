import React, { useState, useContext, useEffect } from 'react';
import { Card, CardHeader, CardTitle, Alert, LoadingSpinner } from '../components/common';
import { PatientViewer, ChatWindow } from '../components/dashboard';
import { consultantAPI } from '../api/client';
import { AuthContext } from '../context/AuthContext';
import { CheckCircle, XCircle, MessageCircle, Eye, User } from 'lucide-react';

export const ConsultantDashboard = ({ onTabChange }) => {
  const { user } = useContext(AuthContext);
  const [tab, setTab] = useState('pending');
  const [pendingRequests, setPendingRequests] = useState([]);
  const [connections, setConnections] = useState([]);
  const [selectedConnection, setSelectedConnection] = useState(null);
  const [showChat, setShowChat] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showProfileForm, setShowProfileForm] = useState(false);
  const [profileData, setProfileData] = useState({
    specialization: user?.specialization || '',
    about: user?.about || '',
    experience_years: user?.experience_years || '',
  });
  const [profileLoading, setProfileLoading] = useState(false);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (onTabChange && typeof onTabChange === 'function') {
      onTabChange(setTab);
    }
  }, []);

  const fetchData = async () => {
    try {
      const [pending, conns] = await Promise.all([
        consultantAPI.getPendingRequests(),
        consultantAPI.getConnections(),
      ]);
      setPendingRequests(pending.data);
      setConnections(conns.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch data');
    } finally {
      setLoading(false);
    }
  };

  const handleAccept = async (connectionId) => {
    try {
      await consultantAPI.acceptConnection(connectionId);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to accept connection');
    }
  };

  const handleReject = async (connectionId) => {
    try {
      await consultantAPI.rejectConnection(connectionId);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to reject connection');
    }
  };

  const handleViewPatient = (connection) => {
    setSelectedConnection(connection);
  };

  const handleChatWithPatient = (connection) => {
    setSelectedConnection(connection);
    setShowChat(true);
  };

  if (loading) return <LoadingSpinner fullScreen />;

  const activeConnections = connections.filter((c) => c.status === 'active');

  // If viewing patient details, show the PatientViewer
  if (selectedConnection && !showChat) {
    return (
      <div className="space-y-6">
        <button
          onClick={() => setSelectedConnection(null)}
          className="px-4 py-2 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300"
        >
          ← Back to Patients
        </button>
        <PatientViewer
          connection={selectedConnection}
          onClose={() => setSelectedConnection(null)}
        />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <Card>
        <div>
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            Welcome, Dr. {user?.username}!
          </h1>
          <p className="text-gray-600">Patient Management Dashboard</p>
        </div>
      </Card>

      {error && <Alert type="error" message={error} />}

      {/* Tabs */}
      <div className="flex gap-2 border-b overflow-x-auto">
        <button
          onClick={() => setTab('pending')}
          className={`px-4 py-3 font-semibold flex items-center gap-2 border-b-2 transition-colors whitespace-nowrap ${
            tab === 'pending'
              ? 'text-blue-600 border-blue-600'
              : 'text-gray-600 border-transparent hover:text-gray-800'
          }`}
        >
          Pending Requests ({pendingRequests.length})
        </button>
        <button
          onClick={() => setTab('active')}
          className={`px-4 py-3 font-semibold flex items-center gap-2 border-b-2 transition-colors whitespace-nowrap ${
            tab === 'active'
              ? 'text-blue-600 border-blue-600'
              : 'text-gray-600 border-transparent hover:text-gray-800'
          }`}
        >
          My Patients ({activeConnections.length})
        </button>
        <button
          onClick={() => setTab('profile')}
          className={`px-4 py-3 font-semibold flex items-center gap-2 border-b-2 transition-colors whitespace-nowrap ${
            tab === 'profile'
              ? 'text-blue-600 border-blue-600'
              : 'text-gray-600 border-transparent hover:text-gray-800'
          }`}
        >
          <User size={20} />
          Profile
        </button>
      </div>

      {/* Pending Requests Tab */}
      {tab === 'pending' && (
        <div className="space-y-4">
          {pendingRequests.length === 0 ? (
            <Card>
              <p className="text-gray-600 text-center py-8">No pending requests</p>
            </Card>
          ) : (
            pendingRequests.map((request) => (
              <Card key={request.connection_id} className="hover:shadow-lg">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-bold text-lg">{request.patient_username}</h3>
                    <p className="text-sm text-gray-600">{request.patient_email}</p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleAccept(request.connection_id)}
                      className="btn-success flex items-center gap-2"
                    >
                      <CheckCircle size={18} />
                      Accept
                    </button>
                    <button
                      onClick={() => handleReject(request.connection_id)}
                      className="btn-danger flex items-center gap-2"
                    >
                      <XCircle size={18} />
                      Reject
                    </button>
                  </div>
                </div>
              </Card>
            ))
          )}
        </div>
      )}

      {/* Active Patients Tab */}
      {tab === 'active' && (
        <div className="space-y-4">
          {activeConnections.length === 0 ? (
            <Card>
              <p className="text-gray-600 text-center py-8">No active connections</p>
            </Card>
          ) : (
            activeConnections.map((connection) => (
              <Card key={connection.id} className="hover:shadow-lg">
                <div className="flex justify-between items-center">
                  <div>
                    <h3 className="font-bold text-lg">Patient ID: {connection.patient_id}</h3>
                    <p className="text-sm text-gray-600">
                      Connected since: {new Date(connection.started_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleViewPatient(connection)}
                      className="btn-primary flex items-center gap-2"
                    >
                      <Eye size={18} />
                      View Details
                    </button>
                    <button
                      onClick={() => handleChatWithPatient(connection)}
                      className="btn-secondary flex items-center gap-2"
                    >
                      <MessageCircle size={18} />
                      Chat
                    </button>
                  </div>
                </div>
              </Card>
            ))
          )}
        </div>
      )}

      {/* Profile Tab */}
      {tab === 'profile' && (
        <Card>
          <CardHeader>
            <CardTitle>Update Your Profile</CardTitle>
          </CardHeader>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              setProfileLoading(true);
              try {
                await consultantAPI.updateProfile(profileData);
                setProfileLoading(false);
                alert('Profile updated successfully!');
              } catch (err) {
                alert(err.response?.data?.detail || 'Failed to update profile');
                setProfileLoading(false);
              }
            }}
            className="space-y-4"
          >
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Specialization
              </label>
              <input
                type="text"
                value={profileData.specialization}
                onChange={(e) =>
                  setProfileData({
                    ...profileData,
                    specialization: e.target.value,
                  })
                }
                className="input-field"
                placeholder="e.g., Cardiology, Neurology"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Years of Experience
              </label>
              <input
                type="number"
                value={profileData.experience_years}
                onChange={(e) =>
                  setProfileData({
                    ...profileData,
                    experience_years: e.target.value,
                  })
                }
                className="input-field"
                placeholder="e.g., 10"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                About You
              </label>
              <textarea
                value={profileData.about}
                onChange={(e) =>
                  setProfileData({
                    ...profileData,
                    about: e.target.value,
                  })
                }
                className="input-field h-32"
                placeholder="Write a brief bio about yourself, your experience, and your approach to healthcare"
              />
            </div>

            <button
              type="submit"
              disabled={profileLoading}
              className="btn-primary disabled:opacity-50"
            >
              {profileLoading ? 'Saving...' : 'Save Profile'}
            </button>
          </form>
        </Card>
      )}

      {/* Chat Window */}
      {showChat && selectedConnection && (
        <ChatWindow
          connectionId={selectedConnection.id}
          onClose={() => {
            setShowChat(false);
            setSelectedConnection(null);
          }}
        />
      )}
    </div>
  );
};
