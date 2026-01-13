import React from 'react';
import { Card } from '../common';
import { Activity } from 'lucide-react';

export const BMIDisplay = ({ height, weight }) => {
  const calculateBMI = () => {
    if (!height || !weight) return null;
    const heightInMeters = height / 100;
    const bmi = weight / (heightInMeters * heightInMeters);
    return bmi.toFixed(2);
  };

  const getBMICategory = (bmi) => {
    if (bmi < 18.5) return { text: 'Underweight', color: 'from-blue-50 to-blue-100', textColor: 'text-blue-600' };
    if (bmi < 25) return { text: 'Normal Weight', color: 'from-green-50 to-green-100', textColor: 'text-green-600' };
    if (bmi < 30) return { text: 'Overweight', color: 'from-yellow-50 to-yellow-100', textColor: 'text-yellow-600' };
    return { text: 'Obese', color: 'from-red-50 to-red-100', textColor: 'text-red-600' };
  };

  const bmi = calculateBMI();
  const category = bmi ? getBMICategory(parseFloat(bmi)) : null;

  if (!bmi) return null;

  return (
    <div className={`bg-gradient-to-br ${category.color} p-4 rounded-lg`}>
      <div className="flex items-center gap-3 mb-2">
        <Activity className={category.textColor} size={24} />
        <span className="text-gray-700 font-semibold">BMI</span>
      </div>
      <p className={`text-4xl font-bold ${category.textColor}`}>{bmi}</p>
      <p className="text-sm text-gray-600">{category.text}</p>
    </div>
  );
};
