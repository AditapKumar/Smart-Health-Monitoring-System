import React, { useState, useContext, useEffect } from 'react';
import { Card, CardHeader, CardTitle, Alert, LoadingSpinner } from '../components/common';
import { VitalsDisplay, ProfileForm, ConsultantsList, ChatWindow, BMIDisplay, AskAI } from '../components/dashboard';
import { patientAPI } from '../api/client';
import { AuthContext } from '../context/AuthContext';
import { MessageCircle, Activity, Users, User, Brain } from 'lucide-react';

export const PatientDashboard = ({ onTabChange }) => {
  const { user } = useContext(AuthContext);
  const [activeConnection, setActiveConnection] = useState(null);
  const [showChat, setShowChat] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [tab, setTab] = useState('vitals');
  const [latestVitals, setLatestVitals] = useState(null);

  useEffect(() => {
    fetchActiveConnection();
    fetchLatestVitals();
    const interval = setInterval(fetchLatestVitals, 5000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (onTabChange && typeof onTabChange === 'function') {
      onTabChange(setTab);
    }
  }, []);

  const fetchActiveConnection = async () => {
    try {
      const response = await patientAPI.getActiveConnection();
      setActiveConnection(response.data);
      setError(null);
    } catch (err) {
      setActiveConnection(null);
    } finally {
      setLoading(false);
    }
  };

  const fetchLatestVitals = async () => {
    try {
      const response = await patientAPI.getVitals(1);
      if (response.data && response.data.length > 0) {
        setLatestVitals(response.data[0]);
      }
    } catch (err) {
      // Silently fail for vitals refresh
    }
  };

  if (loading) return <LoadingSpinner fullScreen />;

  const tabs = [
    {
      id: 'vitals',
      label: 'Vitals',
      icon: Activity,
      component: VitalsDisplay,
    },
    {
      id: 'ask-ai',
      label: 'Ask AI',
      icon: Brain,
      component: () => <AskAI vitals={latestVitals} />,
    },
    {
      id: 'consultants',
      label: 'Find Consultant',
      icon: Users,
      component: () => activeConnection ? (
        <Card>
          <p className="text-gray-600 text-center py-8">
            ✓ You are already connected to a consultant. To find another consultant, please terminate the current connection first.
          </p>
        </Card>
      ) : <ConsultantsList onConnectionUpdate={fetchActiveConnection} />,
      disabled: !!activeConnection,
    },
    {
      id: 'profile',
      label: 'Profile',
      icon: User,
      component: () => <ProfileForm user={user} onUpdate={fetchActiveConnection} />,
    },
  ];

  const activeTab = tabs.find((t) => t.id === tab);
  const ActiveComponent = activeTab?.component;

  return (
    <div className="space-y-6">
      {/* Header */}
      <Card className='bg-[#253c4c]'>
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold text-black/90 mb-2">
              Welcome, {user?.username}!
            </h1>
            <p className="text-gray-600">Health Monitoring Dashboard</p>
          </div>
          {activeConnection && (
            <button
              onClick={() => setShowChat(true)}
              className="btn-primary flex items-center gap-2"
            >
              <MessageCircle size={20} />
              Chat with Consultant
            </button>
          )}
        </div>
      </Card>

      {activeConnection && (
        <Card>
          <h3 className="font-semibold text-green-600 mb-2">
            ✓ Connected to Consultant
          </h3>
          <p className="text-gray-700">
            You are currently connected to <span className="font-bold">{activeConnection.consultant?.full_name || activeConnection.consultant_username}</span>
          </p>
        </Card>
      )}

      {/* Tab Navigation */}
      <div className="flex flex-wrap gap-2 border-b overflow-x-auto">
        {tabs.map((tabItem) => {
          const Icon = tabItem.icon;
          const isDisabled = tabItem.disabled;
          return (
            <button
              key={tabItem.id}
              onClick={() => !isDisabled && setTab(tabItem.id)}
              disabled={isDisabled}
              className={`px-4 py-3 font-semibold flex items-center gap-2 border-b-2 transition-colors whitespace-nowrap ${
                isDisabled
                  ? 'text-gray-400 border-transparent cursor-not-allowed'
                  : tab === tabItem.id
                    ? 'text-blue-600 border-blue-600'
                    : 'text-gray-600 border-transparent hover:text-gray-800'
              }`}
            >
              <Icon size={20} />
              {tabItem.label}
              {isDisabled && <span className="text-xs">(disabled)</span>}
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      {ActiveComponent && <ActiveComponent />}

      {/* Chat Window */}
      {showChat && activeConnection && (
        <ChatWindow
          connectionId={activeConnection.connection_id}
          onClose={() => setShowChat(false)}
        />
      )}
    </div>
  );
};
