from langchain_core.tools import tool
from datetime import datetime
import pytz

tz = pytz.timezone('Africa/Cairo')

@tool
def get_current_date() -> str:
    """Return the current date."""
    return f"The Current Date: {datetime.now(tz).strftime('%Y-%m-%d')}."
