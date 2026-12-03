
from datetime import datetime
from zoneinfo import ZoneInfo


def get_current_datetime():

    """
    Return the current date and time in India.
    """

    current_time = datetime.now(
        ZoneInfo("Asia/Kolkata")
    )

    return {
        "success": True,
        "date": current_time.strftime("%Y-%m-%d"),
        "time": current_time.strftime("%H:%M:%S"),
        "timezone": "Asia/Kolkata",
        "day": current_time.strftime("%A")
    }
