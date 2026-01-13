import React from 'react';
import { AlertCircle, CheckCircle, Info, AlertTriangle } from 'lucide-react';

export const Alert = ({ type = 'info', title, message, onClose }) => {
  const styles = {
    info: {
      bg: 'bg-blue-50',
      border: 'border-blue-200',
      icon: Info,
      color: 'text-blue-600',
    },
    success: {
      bg: 'bg-green-50',
      border: 'border-green-200',
      icon: CheckCircle,
      color: 'text-green-600',
    },
    warning: {
      bg: 'bg-yellow-50',
      border: 'border-yellow-200',
      icon: AlertTriangle,
      color: 'text-yellow-600',
    },
    error: {
      bg: 'bg-red-50',
      border: 'border-red-200',
      icon: AlertCircle,
      color: 'text-red-600',
    },
  };

  const style = styles[type];
  const Icon = style.icon;

  return (
    <div className={`${style.bg} border ${style.border} rounded-lg p-4 flex gap-3`}>
      <Icon className={`${style.color} flex-shrink-0`} size={20} />
      <div className="flex-1">
        {title && <h3 className={`font-semibold ${style.color}`}>{title}</h3>}
        {message && <p className="text-gray-700 text-sm">{message}</p>}
      </div>
      {onClose && (
        <button
          onClick={onClose}
          className={`${style.color} hover:opacity-70`}
        >
          ×
        </button>
      )}
    </div>
  );
};
