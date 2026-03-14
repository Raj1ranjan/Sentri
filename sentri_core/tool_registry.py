from tools.time_tool import TimeTool
from tools.system_tool import SystemTool
from tools.screen_explain_tool import ScreenExplainTool
from tools.mouse_tool import MouseTool
from tools.ui_vision_tool import UIVisionTool
# 2️⃣ Import the NewsTool
from tools.news_tool import NewsTool

class ToolRegistry:
    def __init__(self, llm=None):
        # Initialize the core tools and register them in the dictionary
        self.tools = {
            "time": TimeTool(),
            "system": SystemTool(),
            "mouse_click": MouseTool(),
        }
        
        # 3️⃣ Register it in __init__
        self.register_tool("news", NewsTool())

        # Only initialize LLM-dependent tools if LLM adapter is provided
        if llm:
            self.tools["screen_explain"] = ScreenExplainTool(llm)
            # Registering the UI Vision Tool
            self.register_tool("ui_vision", UIVisionTool(llm))

    def register_tool(self, name: str, tool):
        """Allows for dynamic registration of new tools at runtime."""
        self.tools[name] = tool

    def get_tool(self, intent: str):
        """Retrieves a tool instance based on the provided intent string."""
        return self.tools.get(intent)