from pydantic import BaseModel, Field

class BMIInput(BaseModel):
    weight: float = Field(gt=0, description='Body weight in kilograms')
    height: float = Field(gt=0, description='Height in METERS, e.g. 1.75')

class GrowthInput(BaseModel):
    initial_money: float = Field(gt=0, description='The starting amount of money you invest, save, or borrow.')
    monthly_percentage: float = Field(gt=0, description='The monthly percentage rate charged or earned, written as a decimal.')
    months: int = Field(gt=0, description='The total length of time the money grows or is borrowed, measured in months.')

