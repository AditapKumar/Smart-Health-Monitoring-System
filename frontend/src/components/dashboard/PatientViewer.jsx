import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, Alert, LoadingSpinner } from '../common';
import { VitalsChart, BMIDisplay } from './index';
import { consultantAPI } from '../../api/client';
import { Heart, Wind, Thermometer, LogOut, Download } from 'lucide-react';

export const PatientViewer = ({ connection, onClose }) => {
  const [patientProfile, setPatientProfile] = useState(null);
  const [patientVitals, setPatientVitals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [tab, setTab] = useState('vitals');
  const [showGraphs, setShowGraphs] = useState(false);

  useEffect(() => {
    if (connection) {
      fetchPatientData();
    }
  }, [connection]);

  const fetchPatientData = async () => {
    try {
      setLoading(true);
      const [profile, vitals] = await Promise.all([
        consultantAPI.getPatientProfile(connection.id),
        consultantAPI.getPatientVitals(connection.id, 100),
      ]);
      setPatientProfile(profile.data);
      setPatientVitals(vitals.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch patient data');
    } finally {
      setLoading(false);
    }
  };

  const handleTerminate = async () => {
    if (window.confirm('Are you sure you want to terminate this connection?')) {
      try {
        await consultantAPI.terminateConnection(connection.id);
        onClose();
      } catch (err) {
        alert(err.response?.data?.detail || 'Failed to terminate connection');
      }
    }
  };

  if (loading) return <LoadingSpinner />;

  const latestVitals = patientVitals[0];

  const tabs = [
    {
      id: 'vitals',
      label: 'Vitals',
      icon: '📊',
    },
    {
      id: 'profile',
      label: 'Profile',
      icon: '👤',
    },
  ];

  return (
    <div className="space-y-6">
      {error && <Alert type="error" message={error} />}

      {/* Patient Header */}
      <Card>
        <div className="flex justify-between items-start">
          <div>
            <h2 className="text-2xl font-bold text-gray-800">
              {patientProfile?.username}
            </h2>
            <p className="text-gray-600">{patientProfile?.email}</p>
            <p className="text-sm text-gray-500">
              Connected since: {new Date(connection.started_at).toLocaleDateString()}
            </p>
          </div>
          <button
            onClick={handleTerminate}
            className="btn-danger flex items-center gap-2"
          >
            <LogOut size={18} />
            Terminate
          </button>
        </div>
      </Card>

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b">
        {tabs.map((tabItem) => (
          <button
            key={tabItem.id}
            onClick={() => setTab(tabItem.id)}
            className={`px-4 py-3 font-semibold flex items-center gap-2 border-b-2 transition-colors ${
              tab === tabItem.id
                ? 'text-blue-600 border-blue-600'
                : 'text-gray-600 border-transparent hover:text-gray-800'
            }`}
          >
            <span>{tabItem.icon}</span>
            {tabItem.label}
          </button>
        ))}
      </div>

      {/* Vitals Tab */}
      {tab === 'vitals' && (
        <div className="space-y-6">
          {/* Live Vitals */}
          {latestVitals && (
            <Card>
              <CardHeader>
                <CardTitle className="text-2xl">Live Vitals</CardTitle>
              </CardHeader>
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="bg-gradient-to-br from-red-50 to-red-100 p-4 rounded-lg">
                  <div className="flex items-center gap-3 mb-2">
                    <Heart className="text-red-600" size={24} />
                    <span className="text-gray-700 font-semibold">Heart Rate</span>
                  </div>
                  <p className="text-4xl font-bold text-red-600">
                    {latestVitals.heart_rate}
                  </p>
                  <p className="text-sm text-gray-600">bpm</p>
                </div>

                <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-lg">
                  <div className="flex items-center gap-3 mb-2">
                    <Wind className="text-blue-600" size={24} />
                    <span className="text-gray-700 font-semibold">SpO₂</span>
                  </div>
                  <p className="text-4xl font-bold text-blue-600">
                    {latestVitals.spo2}
                  </p>
                  <p className="text-sm text-gray-600">%</p>
                </div>

                <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 p-4 rounded-lg">
                  <div className="flex items-center gap-3 mb-2">
                    <Thermometer className="text-yellow-600" size={24} />
                    <span className="text-gray-700 font-semibold">Temperature</span>
                  </div>
                  <p className="text-4xl font-bold text-yellow-600">
                    {latestVitals.temperature}
                  </p>
                  <p className="text-sm text-gray-600">°C</p>
                </div>

                <BMIDisplay
                  height={patientProfile?.height}
                  weight={patientProfile?.weight}
                />
              </div>
            </Card>
          )}

          {/* Toggle Graphs Button */}
          <div className="flex justify-between items-center">
            <h3 className="text-xl font-bold text-gray-800">Vitals History</h3>
            <button
              onClick={() => setShowGraphs(!showGraphs)}
              className={`px-4 py-2 rounded-lg font-semibold transition-colors ${
                showGraphs
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
              }`}
            >
              {showGraphs ? 'Hide Graphs' : 'Show Graphs'}
            </button>
          </div>

          {/* Individual Vitals Graphs */}
          {showGraphs && patientVitals.length > 0 && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <VitalsChart
                title="Heart Rate History"
                data={patientVitals}
                dataKey="heart_rate"
                color="#ef4444"
                unit="bpm"
                minValue={40}
                maxValue={150}
              />
              <VitalsChart
                title="SpO₂ History"
                data={patientVitals}
                dataKey="spo2"
                color="#3b82f6"
                unit="%"
                minValue={85}
                maxValue={100}
              />
              <VitalsChart
                title="Temperature History"
                data={patientVitals}
                dataKey="temperature"
                color="#f59e0b"
                unit="°C"
                minValue={35}
                maxValue={40}
              />
            </div>
          )}
        </div>
      )}

      {/* Profile Tab */}
      {tab === 'profile' && (
        <Card>
          <CardHeader>
            <CardTitle>Patient Profile</CardTitle>
          </CardHeader>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold text-gray-700 mb-4">Basic Information</h4>
              <div className="space-y-3">
                <div>
                  <p className="text-sm text-gray-600">Height</p>
                  <p className="text-lg font-semibold text-gray-800">
                    {patientProfile?.height ? `${patientProfile.height} cm` : 'N/A'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Weight</p>
                  <p className="text-lg font-semibold text-gray-800">
                    {patientProfile?.weight ? `${patientProfile.weight} kg` : 'N/A'}
                  </p>
                </div>
                {patientProfile?.height && patientProfile?.weight && (
                  <div>
                    <p className="text-sm text-gray-600">BMI</p>
                    <p className="text-lg font-semibold text-gray-800">
                      {(
                        patientProfile.weight /
                        ((patientProfile.height / 100) *
                          (patientProfile.height / 100))
                      ).toFixed(2)}
                    </p>
                  </div>
                )}
              </div>
            </div>

            <div>
              <h4 className="font-semibold text-gray-700 mb-4">Medical Information</h4>
              <div className="space-y-3">
                {patientProfile?.medical_history &&
                  patientProfile.medical_history.length > 0 && (
                    <div>
                      <p className="text-sm text-gray-600">Medical History</p>
                      <p className="text-sm text-gray-800">
                        {patientProfile.medical_history.join(', ')}
                      </p>
                    </div>
                  )}
                {patientProfile?.medicines &&
                  patientProfile.medicines.length > 0 && (
                    <div>
                      <p className="text-sm text-gray-600">Medicines</p>
                      <p className="text-sm text-gray-800">
                        {patientProfile.medicines.join(', ')}
                      </p>
                    </div>
                  )}
                {patientProfile?.allergies &&
                  patientProfile.allergies.length > 0 && (
                    <div>
                      <p className="text-sm text-gray-600">Allergies</p>
                      <p className="text-sm text-gray-800">
                        {patientProfile.allergies.join(', ')}
                      </p>
                    </div>
                  )}
                {patientProfile?.pre_existing_conditions &&
                  patientProfile.pre_existing_conditions.length > 0 && (
                    <div>
                      <p className="text-sm text-gray-600">Pre-existing Conditions</p>
                      <p className="text-sm text-gray-800">
                        {patientProfile.pre_existing_conditions.join(', ')}
                      </p>
                    </div>
                  )}
              </div>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
};
