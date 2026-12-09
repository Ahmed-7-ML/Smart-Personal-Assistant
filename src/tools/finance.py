from langchain_core.tools import tool
from ...src.schemas import GrowthInput

@tool(args_schema=GrowthInput)
def calculate_growth(
    initial_money: float,
    monthly_percentage: float,
    months: int
) -> str:
    """Calculate the growth of money over time."""
    final_amount = initial_money * ((1 + monthly_percentage / 100) ** months)
    return (
        f"Starting with ${initial_money:,.2f}, "
        f"the final amount is ${final_amount:,.2f}"
    )
