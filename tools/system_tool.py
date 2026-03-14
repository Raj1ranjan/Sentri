# tools/system_tool.py

import psutil
from tools.base_tool import BaseTool


class SystemTool(BaseTool):
    name = "system"

    def execute(self, user_input: str) -> dict:
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent

        return {
            "type": "system_result",
            "cpu_percent": cpu,
            "ram_percent": ram
        }