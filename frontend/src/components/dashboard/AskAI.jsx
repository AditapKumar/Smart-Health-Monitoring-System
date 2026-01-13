import React, { useState, useContext } from 'react';
import { AuthContext } from '../../context/AuthContext';
import { patientAPI } from '../../api/client';
import { Send, Loader } from 'lucide-react';
import { Alert } from '../common';

export const AskAI = ({ vitals }) => {
  const { user } = useContext(AuthContext);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      // Prepare vitals context for AI
      const vitalsContext = vitals ? {
        heart_rate: vitals.heart_rate,
        spo2: vitals.spo2,
        temperature: vitals.temperature,
        height: user?.height,
        weight: user?.weight,
      } : null;

      const response = await patientAPI.askAI({
        question: userMessage.content,
        vitals: vitalsContext,
      });

      const aiMessage = {
        role: 'assistant',
        content: response.data.answer || 'I could not process your question. Please try again.',
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, aiMessage]);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to get AI response. Please try again.');
      // Remove the last user message if AI fails
      setMessages((prev) => prev.slice(0, -1));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-gray-800 mb-2">Health AI Assistant</h2>
        <p className="text-gray-600">
          Ask health-related questions and get insights based on your latest vitals
        </p>
      </div>

      {/* Vitals Summary */}
      {vitals && (
        <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
          <h3 className="font-semibold text-blue-900 mb-3">Latest Vitals Context</h3>
          <div className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <span className="text-blue-700 font-medium">Heart Rate:</span>
              <p className="text-blue-900 font-bold">{vitals.heart_rate} bpm</p>
            </div>
            <div>
              <span className="text-blue-700 font-medium">SpO₂:</span>
              <p className="text-blue-900 font-bold">{vitals.spo2}%</p>
            </div>
            <div>
              <span className="text-blue-700 font-medium">Temperature:</span>
              <p className="text-blue-900 font-bold">{vitals.temperature}°C</p>
            </div>
            {user?.height && user?.weight && (
              <div>
                <span className="text-blue-700 font-medium">BMI:</span>
                <p className="text-blue-900 font-bold">
                  {(user.weight / (user.height * user.height)).toFixed(1)}
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Chat Messages */}
      <div className="bg-gray-50 rounded-lg border border-gray-200 h-96 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center text-gray-500">
              <p>Start a conversation with your AI Health Assistant</p>
              <p className="text-sm mt-2">Ask about your vitals, health tips, or lifestyle advice</p>
            </div>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-xs px-4 py-2 rounded-lg ${
                  msg.role === 'user'
                    ? 'bg-blue-600 text-white rounded-br-none'
                    : 'bg-gray-200 text-gray-800 rounded-bl-none'
                }`}
              >
                <p className="text-sm">{msg.content}</p>
                <p
                  className={`text-xs mt-1 ${
                    msg.role === 'user' ? 'text-blue-100' : 'text-gray-600'
                  }`}
                >
                  {new Date(msg.timestamp).toLocaleTimeString()}
                </p>
              </div>
            </div>
          ))
        )}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-300 text-gray-800 px-4 py-2 rounded-lg rounded-bl-none">
              <Loader size={18} className="animate-spin" />
            </div>
          </div>
        )}
      </div>

      {/* Error Display */}
      {error && <Alert type="error">{error}</Alert>}

      {/* Input Area */}
      <div className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => {
            if (e.key === 'Enter' && !loading) {
              handleSendMessage();
            }
          }}
          placeholder="Type your health question..."
          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          disabled={loading}
        />
        <button
          onClick={handleSendMessage}
          disabled={loading || !input.trim()}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? <Loader size={20} className="animate-spin" /> : <Send size={20} />}
        </button>
      </div>

      {/* Disclaimer */}
      <p className="text-xs text-gray-500 text-center">
        AI Assistant provides general health information and is not a substitute for professional medical advice.
        Always consult with your consultant or healthcare provider for serious concerns.
      </p>
    </div>
  );
};
