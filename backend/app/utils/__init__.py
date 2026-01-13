"""Utility functions for the application"""

from datetime import datetime


def calculate_bmi(height: float, weight: float) -> float:
    """
    Calculate BMI from height and weight
    
    Args:
        height: Height in cm
        weight: Weight in kg
        
    Returns:
        BMI value rounded to 2 decimal places
    """
    if height <= 0 or weight <= 0:
        return 0.0
    
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)


def get_bmi_category(bmi: float) -> str:
    """Get BMI category"""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"
