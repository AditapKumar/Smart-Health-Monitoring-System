import React, { useEffect, useState, useContext } from 'react';
import { patientAPI } from '../../api/client';
import { Alert, LoadingSpinner, Card, CardHeader, CardTitle } from '../common';
import { VitalsChart, BMIDisplay } from './index';
import { Activity, Heart, Wind, Thermometer } from 'lucide-react';
import { AuthContext } from '../../context/AuthContext';

export const VitalsDisplay = () => {
  const { user } = useContext(AuthContext);
  const [vitals, setVitals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showGraphs, setShowGraphs] = useState(false);

  useEffect(() => {
    fetchVitals();
    const interval = setInterval(fetchVitals, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchVitals = async () => {
    try {
      const response = await patientAPI.getVitals(100);
      setVitals(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch vitals');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  const latestVitals = vitals[0];

  return (
    <div className="space-y-6">
      {error && <Alert type="error" message={error} />}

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
              <p className="text-4xl font-bold text-red-600">{latestVitals.heart_rate}</p>
              <p className="text-sm text-gray-600">bpm</p>
            </div>

            <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-lg">
              <div className="flex items-center gap-3 mb-2">
                <Wind className="text-blue-600" size={24} />
                <span className="text-gray-700 font-semibold">SpO₂</span>
              </div>
              <p className="text-4xl font-bold text-blue-600">{latestVitals.spo2}</p>
              <p className="text-sm text-gray-600">%</p>
            </div>

            <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 p-4 rounded-lg">
              <div className="flex items-center gap-3 mb-2">
                <Thermometer className="text-yellow-600" size={24} />
                <span className="text-gray-700 font-semibold">Temperature</span>
              </div>
              <p className="text-4xl font-bold text-yellow-600">{latestVitals.temperature}</p>
              <p className="text-sm text-gray-600">°C</p>
            </div>

            <BMIDisplay height={user?.height} weight={user?.weight} />
          </div>
        </Card>
      )}

      {/* Toggle Graphs Button */}
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-800">Vitals History</h2>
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
      {showGraphs && vitals.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <VitalsChart
            title="Heart Rate History"
            data={vitals}
            dataKey="heart_rate"
            color="#ef4444"
            unit="bpm"
            minValue={40}
            maxValue={150}
          />
          <VitalsChart
            title="SpO₂ History"
            data={vitals}
            dataKey="spo2"
            color="#3b82f6"
            unit="%"
            minValue={85}
            maxValue={100}
          />
          <VitalsChart
            title="Temperature History"
            data={vitals}
            dataKey="temperature"
            color="#f59e0b"
            unit="°C"
            minValue={35}
            maxValue={40}
          />
        </div>
      )}
    </div>
  );
};
