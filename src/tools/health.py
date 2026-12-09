"""Caclulate the BMI Index and Compare the Weight Category"""

from langchain_core.tools import tool
from ...src.schemas import BMIInput

@tool(args_schema=BMIInput)
def calculate_bmi(weight: float, height: float) -> str:
    """Calculate Body Mass Index and return the weight category."""
    bmi = weight / (height**2)
    if bmi < 18.5:
        return f"Your BMI is {bmi:.2f}. You are underweight."
    elif bmi < 25:
        return f"Your BMI is {bmi:.2f}. You have a normal weight."
    elif bmi < 30:
        return f"Your BMI is {bmi:.2f}. You are overweight."
    else:
        return f"Your BMI is {bmi:.2f}. You are obese."
