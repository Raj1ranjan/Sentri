# brain/tools_registry.py

from datetime import datetime

class ToolsRegistry:

    def execute(self, tool_name: str) -> str:
        if tool_name == "time":
            return datetime.now().strftime("Current time: %H:%M:%S")

        if tool_name == "date":
            return datetime.now().strftime("Today's date: %Y-%m-%d")

        return "Tool not implemented."