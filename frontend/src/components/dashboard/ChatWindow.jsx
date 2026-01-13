import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, Alert, LoadingSpinner } from '../common';
import { patientAPI, chatAPI } from '../../api/client';
import { Send } from 'lucide-react';

export const ChatWindow = ({ connectionId, onClose }) => {
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchMessages();
    const interval = setInterval(fetchMessages, 2000);
    return () => clearInterval(interval);
  }, [connectionId]);

  const fetchMessages = async () => {
    try {
      const response = await chatAPI.getMessages(connectionId, 50);
      setMessages(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch messages');
    } finally {
      setLoading(false);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!newMessage.trim()) return;

    setSending(true);
    try {
      await chatAPI.sendMessage(connectionId, newMessage);
      setNewMessage('');
      fetchMessages();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to send message');
    } finally {
      setSending(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <Card className="flex flex-col h-96">
      <CardHeader>
        <div className="flex justify-between items-center">
          <CardTitle>Chat</CardTitle>
          <button onClick={onClose} className="text-gray-500 hover:text-gray-700">
            ×
          </button>
        </div>
      </CardHeader>

      {error && <Alert type="error" message={error} />}

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.sender_role === 'patient' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-xs px-4 py-2 rounded-lg ${
                msg.sender_role === 'patient'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-800'
              }`}
            >
              <p className="text-sm">{msg.message}</p>
              <p className="text-xs opacity-70 mt-1">
                {new Date(msg.timestamp).toLocaleTimeString()}
              </p>
            </div>
          </div>
        ))}
      </div>

      <form onSubmit={handleSend} className="p-4 border-t flex gap-2">
        <input
          type="text"
          value={newMessage}
          onChange={(e) => setNewMessage(e.target.value)}
          placeholder="Type a message..."
          className="input-field flex-1"
        />
        <button
          type="submit"
          disabled={sending || !newMessage.trim()}
          className="btn-primary disabled:opacity-50 flex items-center gap-2"
        >
          <Send size={18} />
        </button>
      </form>
    </Card>
  );
};
