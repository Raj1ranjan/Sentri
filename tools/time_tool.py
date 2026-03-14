# tools/time_tool.py

from datetime import datetime
from tools.base_tool import BaseTool


class TimeTool(BaseTool):
    name = "time"

    def execute(self, user_input: str) -> dict:
        now = datetime.now()

        return {
            "type": "time_result",
            "current_time": now.strftime("%H:%M:%S"),
            "date": now.strftime("%Y-%m-%d")
        }