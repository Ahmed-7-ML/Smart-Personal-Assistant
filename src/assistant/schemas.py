from pydantic import BaseModel, Field


class BMIInput(BaseModel):
    weight: float = Field(gt=0, description="Body weight in kilograms (kg)")
    height: float = Field(
        gt=0, description="Height in METERS, e.g. 1.75 (not cm)")


class GrowthInput(BaseModel):
    initial_money: float = Field(
        gt=0, description="The starting amount of money, e.g. 1000")
    monthly_percentage: float = Field(
        description="Monthly rate in PERCENT: 5 means 5%, 0.5 means 0.5%. "
        "Use a negative number for a monthly loss."
    )
    months: int = Field(gt=0, le=1200, description="Total number of months (whole number)")
