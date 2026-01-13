import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, Alert, LoadingSpinner, Modal } from '../common';
import { patientAPI } from '../../api/client';
import { UserPlus, MessageCircle, Phone } from 'lucide-react';

export const ConsultantsList = ({ onConnectionUpdate }) => {
  const [consultants, setConsultants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedConsultant, setSelectedConsultant] = useState(null);
  const [requesting, setRequesting] = useState(false);

  useEffect(() => {
    fetchConsultants();
  }, []);

  const fetchConsultants = async () => {
    try {
      const response = await patientAPI.getAvailableConsultants();
      setConsultants(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch consultants');
    } finally {
      setLoading(false);
    }
  };

  const handleConnect = async () => {
    if (!selectedConsultant) return;
    setRequesting(true);

    try {
      await patientAPI.requestConnection(selectedConsultant.id);
      setSelectedConsultant(null);
      if (onConnectionUpdate) onConnectionUpdate();
      fetchConsultants();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to request connection');
    } finally {
      setRequesting(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <>
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <UserPlus size={24} />
            Available Consultants
          </CardTitle>
        </CardHeader>

        {error && <Alert type="error" message={error} />}

        {consultants.length === 0 ? (
          <p className="text-gray-600 text-center py-8">No consultants available</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {consultants.map((consultant) => (
              <div
                key={consultant.id}
                className="border rounded-lg p-4 hover:shadow-lg transition-shadow"
              >
                <h3 className="font-bold text-lg text-gray-800 mb-2">
                  {consultant.username}
                </h3>

                {consultant.qualifications && (
                  <p className="text-sm text-gray-600 mb-2">
                    <span className="font-semibold">Qualifications:</span> {consultant.qualifications}
                  </p>
                )}

                {consultant.medical_expertise && (
                  <p className="text-sm text-gray-600 mb-2">
                    <span className="font-semibold">Expertise:</span> {consultant.medical_expertise}
                  </p>
                )}

                {consultant.about && (
                  <p className="text-sm text-gray-600 mb-4">{consultant.about}</p>
                )}

                <button
                  onClick={() => setSelectedConsultant(consultant)}
                  className="btn-primary w-full"
                >
                  Request Connection
                </button>
              </div>
            ))}
          </div>
        )}
      </Card>

      {/* Connection Request Modal */}
      <Modal
        isOpen={!!selectedConsultant}
        onClose={() => setSelectedConsultant(null)}
        title="Request Connection"
      >
        <div className="space-y-4">
          <p className="text-gray-700">
            Request a connection with <span className="font-bold">{selectedConsultant?.username}</span>?
          </p>
          <div className="flex gap-3">
            <button
              onClick={handleConnect}
              disabled={requesting}
              className="btn-primary flex-1 disabled:opacity-50"
            >
              {requesting ? 'Requesting...' : 'Confirm'}
            </button>
            <button
              onClick={() => setSelectedConsultant(null)}
              className="btn-secondary flex-1"
            >
              Cancel
            </button>
          </div>
        </div>
      </Modal>
    </>
  );
};
