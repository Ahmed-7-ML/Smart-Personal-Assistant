from langchain_core.tools import tool
from datetime import datetime

@tool
def get_current_date() -> str:
    """Return the current date."""
    return f"The Current Date: {datetime.today().strftime('%Y-%m-%d')}."
