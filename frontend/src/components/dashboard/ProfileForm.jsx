import React, { useState, useMemo, useEffect } from 'react';
import { Card, CardHeader, CardTitle, Alert } from '../common';
import { patientAPI } from '../../api/client';
import { BMIDisplay } from './index';

export const ProfileForm = ({ user, onUpdate }) => {
  const [formData, setFormData] = useState({
    height: user?.height || '',
    weight: user?.weight || '',
    medical_history: user?.medical_history?.join(', ') || '',
    medicines: user?.medicines?.join(', ') || '',
    allergies: user?.allergies?.join(', ') || '',
    pre_existing_conditions: user?.pre_existing_conditions?.join(', ') || '',
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  // Update form data when user prop changes
  useEffect(() => {
    setFormData({
      height: user?.height || '',
      weight: user?.weight || '',
      medical_history: user?.medical_history?.join(', ') || '',
      medicines: user?.medicines?.join(', ') || '',
      allergies: user?.allergies?.join(', ') || '',
      pre_existing_conditions: user?.pre_existing_conditions?.join(', ') || '',
    });
  }, [user]);

  const calculatedBMI = useMemo(() => {
    if (!formData.height || !formData.weight) return null;
    const heightInMeters = parseFloat(formData.height) / 100;
    const weight = parseFloat(formData.weight);
    return weight / (heightInMeters * heightInMeters);
  }, [formData.height, formData.weight]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(false);

    try {
      const updateData = {
        height: formData.height ? parseFloat(formData.height) : null,
        weight: formData.weight ? parseFloat(formData.weight) : null,
        medical_history: formData.medical_history
          .split(',')
          .map((item) => item.trim())
          .filter(Boolean),
        medicines: formData.medicines
          .split(',')
          .map((item) => item.trim())
          .filter(Boolean),
        allergies: formData.allergies
          .split(',')
          .map((item) => item.trim())
          .filter(Boolean),
        pre_existing_conditions: formData.pre_existing_conditions
          .split(',')
          .map((item) => item.trim())
          .filter(Boolean),
      };

      await patientAPI.updateProfile(updateData);
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3000);
      if (onUpdate) onUpdate();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Health Profile</CardTitle>
      </CardHeader>
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && <Alert type="error" message={error} />}
        {success && <Alert type="success" message="Profile updated successfully!" />}

        {/* Height and Weight with BMI Display */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Height (cm)
            </label>
            <input
              type="number"
              name="height"
              value={formData.height}
              onChange={handleChange}
              className="input-field"
              step="0.1"
              min="0"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Weight (kg)
            </label>
            <input
              type="number"
              name="weight"
              value={formData.weight}
              onChange={handleChange}
              className="input-field"
              step="0.1"
              min="0"
            />
          </div>
          <div className="flex items-end">
            <BMIDisplay height={formData.height} weight={formData.weight} />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Medical History (comma-separated)
          </label>
          <textarea
            name="medical_history"
            value={formData.medical_history}
            onChange={handleChange}
            className="input-field resize-vertical"
            rows="2"
            placeholder="e.g., Diabetes, Hypertension"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Medicines (comma-separated)
          </label>
          <textarea
            name="medicines"
            value={formData.medicines}
            onChange={handleChange}
            className="input-field resize-vertical"
            rows="2"
            placeholder="e.g., Metformin, Lisinopril"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Allergies (comma-separated)
          </label>
          <textarea
            name="allergies"
            value={formData.allergies}
            onChange={handleChange}
            className="input-field resize-vertical"
            rows="2"
            placeholder="e.g., Penicillin, Peanuts"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Pre-existing Conditions (comma-separated)
          </label>
          <textarea
            name="pre_existing_conditions"
            value={formData.pre_existing_conditions}
            onChange={handleChange}
            className="input-field resize-vertical"
            rows="2"
            placeholder="e.g., Asthma, Type 2 Diabetes"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="btn-primary w-full disabled:opacity-50"
        >
          {loading ? 'Updating...' : 'Update Profile'}
        </button>
      </form>
    </Card>
  );
};
